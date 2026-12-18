package app.stremioorigin.tv;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.content.pm.SigningInfo;
import android.os.Build;

import java.security.MessageDigest;

/*
 * None of the other fixes in this pass (SecureLicenseStore's Keystore-backed MAC, the elapsedRealtime
 * offline grace) stop the most thorough bypass: taking the APK, deleting the license check from the
 * source, and rebuilding + re-signing it with a different key. On-device code can never fully close
 * that -- whoever controls the binary controls what it does -- but it CAN detect that this happened
 * and refuse to run, which is the standard mitigation (signature pinning). It only raises the bar
 * (an attacker can still patch this check out too); it is not a substitute for the server being the
 * authority on anything that actually matters, and this patch set does not claim otherwise.
 *
 * Enforcement is skipped whenever dev_hooks is on (debuggable or SB_DEVHOOKS=1 builds), same escape
 * hatch already used elsewhere in this project, and when EXPECTED_CERT_SHA256 is empty -- i.e. a
 * build made without the real release keystore (CI, another contributor's own build) is left alone
 * rather than being bricked. Wire BuildConfig.EXPECTED_CERT_SHA256 by configuring signingConfigs in
 * app/build.gradle; it already computes this for you from that same keystore.
 */
final class TamperCheck {
    private TamperCheck() {}

    static boolean signatureMatchesExpected(Context c) {
        String expected = BuildConfig.EXPECTED_CERT_SHA256;
        if (expected == null || expected.isEmpty()) return true; // not configured for this build: don't enforce

        try {
            for (String actual : currentCertSha256List(c)) {
                if (expected.equalsIgnoreCase(actual)) return true;
            }
            return false;
        } catch (Exception e) {
            return true; // couldn't read our own signature: fail open rather than brick the app over an OS quirk
        }
    }

    private static java.util.List<String> currentCertSha256List(Context c) throws Exception {
        java.util.List<String> out = new java.util.ArrayList<>();
        PackageManager pm = c.getPackageManager();
        if (Build.VERSION.SDK_INT >= 28) {
            PackageInfo info = pm.getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNING_CERTIFICATES);
            SigningInfo si = info.signingInfo;
            Signature[] sigs = si.hasMultipleSigners() ? si.getApkContentsSigners() : si.getSigningCertificateHistory();
            for (Signature s : sigs) out.add(sha256Hex(s.toByteArray()));
        } else {
            @SuppressWarnings("deprecation")
            PackageInfo info = pm.getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNATURES);
            @SuppressWarnings("deprecation")
            Signature[] sigs = info.signatures;
            for (Signature s : sigs) out.add(sha256Hex(s.toByteArray()));
        }
        return out;
    }

    private static String sha256Hex(byte[] data) throws Exception {
        byte[] d = MessageDigest.getInstance("SHA-256").digest(data);
        StringBuilder sb = new StringBuilder();
        for (byte b : d) sb.append(String.format("%02x", b));
        return sb.toString();
    }
}
