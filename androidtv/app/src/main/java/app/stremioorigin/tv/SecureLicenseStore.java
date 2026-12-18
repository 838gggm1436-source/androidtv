package app.stremioorigin.tv;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;

import java.security.KeyStore;
import javax.crypto.KeyGenerator;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/*
 * Why this file exists (see the security audit): the old code trusted whatever was sitting in
 * SharedPreferences("lic", ...), and MainActivity trusted a plain boolean Intent extra on top of
 * that. Both are writable by anything that can reach the app (another app via the exported
 * activity, adb, a rooted shell editing the prefs XML). Nothing here can stop someone who can
 * recompile and re-sign the APK -- that is a different, harder problem (see TamperCheck) -- but
 * this closes the "one adb command" and "edit a text file" versions of the bypass by tying the
 * cached license to a secret key that:
 *   - lives in the Android Keystore (API 23+), so it is not exportable even with root, and
 *   - is unique per app-install, so a value copied from one device/install is useless on another.
 *
 * On API < 23 (no AndroidKeyStore HMAC support, no EncryptedSharedPreferences) we fall back to a
 * weaker, in-process-only HMAC key. It still stops "edit the XML by hand", but a determined
 * attacker who can read the app's private storage *and* understands the fallback can reconstruct
 * it. That tradeoff is documented, not hidden: very old (pre-2015) TV boxes are the only devices
 * that see the weaker path.
 */
final class SecureLicenseStore {
    private static final String KEYSTORE = "AndroidKeyStore";
    private static final String KEY_ALIAS = "stremioorigin_lic_hmac_v1";
    private static final String PREFS_NAME = "lic_secure";

    private SecureLicenseStore() {}

    /** Plain (non-crypto) prefs, used only as a fallback on APIs without EncryptedSharedPreferences. */
    private static SharedPreferences plainPrefs(Context c) {
        return c.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }

    static SharedPreferences prefs(Context c) {
        if (Build.VERSION.SDK_INT >= 23) {
            try {
                androidx.security.crypto.MasterKey mk = new androidx.security.crypto.MasterKey.Builder(c)
                        .setKeyScheme(androidx.security.crypto.MasterKey.KeyScheme.AES256_GCM)
                        .build();
                return androidx.security.crypto.EncryptedSharedPreferences.create(
                        c, PREFS_NAME, mk,
                        androidx.security.crypto.EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
                        androidx.security.crypto.EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM);
            } catch (Exception e) {
                /* corrupt keystore entry from an OS/ROM bug, or a device that lies about support:
                   fall through to plain storage rather than crash-looping the app */
            }
        }
        return plainPrefs(c);
    }

    private static SecretKey keystoreKey() throws Exception {
        KeyStore ks = KeyStore.getInstance(KEYSTORE);
        ks.load(null);
        if (!ks.containsAlias(KEY_ALIAS)) {
            KeyGenerator kg = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_HMAC_SHA256, KEYSTORE);
            kg.init(new KeyGenParameterSpec.Builder(KEY_ALIAS, KeyProperties.PURPOSE_SIGN)
                    .build());
            kg.generateKey();
        }
        return (SecretKey) ks.getKey(KEY_ALIAS, null);
    }

    /* Weak fallback for API < 23: derived from install-specific data (ANDROID_ID + package name),
       so it differs per device/app-id at least, even though it is not Keystore-protected. */
    private static SecretKey fallbackKey(Context c) throws Exception {
        String seed = LicenseManager.deviceId(c) + ":" + c.getPackageName() + ":stremioorigin-lic-fallback";
        javax.crypto.spec.SecretKeySpec spec = new javax.crypto.spec.SecretKeySpec(
                java.security.MessageDigest.getInstance("SHA-256").digest(seed.getBytes("UTF-8")),
                "HmacSHA256");
        return spec;
    }

    /** HMAC-SHA256 over the given fields, hex/base64 encoded. Returns null on failure (caller should then treat the session as untrusted). */
    static String mac(Context c, String... fields) {
        try {
            SecretKey key = Build.VERSION.SDK_INT >= 23 ? keystoreKey() : fallbackKey(c);
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(key);
            StringBuilder sb = new StringBuilder();
            for (String f : fields) sb.append(f == null ? "" : f).append('|');
            byte[] out = mac.doFinal(sb.toString().getBytes("UTF-8"));
            return Base64.encodeToString(out, Base64.NO_WRAP);
        } catch (Exception e) {
            return null;
        }
    }

    /** Constant-time compare so a timing side channel can't help guess the tag byte-by-byte. */
    static boolean macEquals(String a, String b) {
        if (a == null || b == null) return false;
        byte[] x = a.getBytes(), y = b.getBytes();
        if (x.length != y.length) return false;
        int r = 0;
        for (int i = 0; i < x.length; i++) r |= x[i] ^ y[i];
        return r == 0;
    }
}
