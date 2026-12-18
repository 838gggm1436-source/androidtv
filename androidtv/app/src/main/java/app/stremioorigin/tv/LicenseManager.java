package app.stremioorigin.tv;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.provider.Settings;
import org.json.JSONObject;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class LicenseManager {
  static final String VERIFY = "https://f1.gggm1436.workers.dev/verify";
  public interface Callback { void done(boolean ok, String error); }

  public static String deviceId(Context c) {
    return Settings.Secure.getString(c.getContentResolver(), Settings.Secure.ANDROID_ID);
  }

  static Context appCtx;
  static String iptvExp = "";
  static synchronized void writeInfo() {
    try {
      Context c = appCtx; if (c == null) return;
      long exp = SecureLicenseStore.prefs(c).getLong("exp", 0);
      java.io.File d = new java.io.File(c.getFilesDir(), "data"); d.mkdirs();
      try (java.io.FileOutputStream o = new java.io.FileOutputStream(new java.io.File(d, "license.txt"))) {
        o.write((exp + "\n" + iptvExp + "\n").getBytes("UTF-8"));
      }
    } catch (Exception e) { }
  }
  public static void setIptv(String e) { iptvExp = e == null ? "" : e; writeInfo(); }

  public static String saved(Context c) {
    return SecureLicenseStore.prefs(c).getString("code", null);
  }

  /*
   * Replaces the old "trust whatever MainActivity's Intent extra says" gate. This is the one
   * place that decides whether a cached (not-just-verified-this-second) license is good enough to
   * skip LicenseActivity. It is deliberately NOT driven by anything the caller passes in: it reads
   * only from the tamper-evident store below, so an exported-activity / adb / another-app Intent
   * extra can no longer grant access.
   *
   * Audit note on what this does and does not fix: the MAC stops a casual edit of the stored
   * values (root shell, backup/restore, another app with storage access) because recomputing a
   * valid MAC requires the per-install Keystore key. It does NOT stop someone who patches the APK
   * itself and re-signs it -- no on-device check can fully prevent that; TamperCheck (signature
   * pinning) raises that bar separately but can still be removed by a sufficiently motivated
   * attacker who edits the same source. There is no substitute for the server also being the
   * source of truth for anything that actually costs you money (e.g. re-checking server-side on
   * the backend for playback-gated actions), which is outside what a client-only patch can give you.
   */
  public static boolean hasValidLocalSession(Context c) {
    SharedPreferences p = SecureLicenseStore.prefs(c);
    String code = p.getString("code", null);
    long exp = p.getLong("exp", 0);
    long lastOkWall = p.getLong("last_ok", 0);
    long lastOkBoot = p.getLong("last_ok_boot", -1);
    String storedMac = p.getString("mac", null);

    if (code == null || exp <= 0 || storedMac == null) return false;
    String expected = SecureLicenseStore.mac(c, code, String.valueOf(exp), String.valueOf(lastOkWall), String.valueOf(lastOkBoot));
    if (!SecureLicenseStore.macEquals(expected, storedMac)) return false; // tampered or copied from elsewhere

    long now = System.currentTimeMillis();
    if (exp > now) return true; // still within the server-granted period

    // Past "exp": only the same short offline grace as before, but anchored to the monotonic
    // boot clock (SystemClock.elapsedRealtime) instead of wall-clock time, so winding the date
    // backward no longer manufactures grace. A reboot resets elapsedRealtime to 0, which makes the
    // grace fail closed (denies access) rather than fail open after a restart -- intentional: the
    // worst case is asking an honest, briefly-offline user to reconnect once after a reboot, which
    // is a much smaller cost than an unlimited offline bypass.
    if (lastOkBoot < 0) return false;
    long bootNow = SystemClock.elapsedRealtime();
    boolean withinGrace = bootNow >= lastOkBoot && (bootNow - lastOkBoot) < 2 * 86400000L;
    return withinGrace;
  }

  public static void check(Context c, String code, Callback cb) {
    appCtx = c.getApplicationContext();
    new Thread(() -> {
      boolean ok = false; String err = "network";
      try {
        HttpURLConnection h = (HttpURLConnection) new URL(VERIFY).openConnection();
        h.setRequestMethod("POST"); h.setDoOutput(true);
        h.setConnectTimeout(8000); h.setReadTimeout(8000);
        h.setRequestProperty("Content-Type", "application/json");
        JSONObject b = new JSONObject();
        b.put("code", code); b.put("device", deviceId(c));
        try (OutputStream o = h.getOutputStream()) { o.write(b.toString().getBytes("UTF-8")); }
        java.util.Scanner s = new java.util.Scanner(h.getInputStream(), "UTF-8").useDelimiter("\\A");
        JSONObject r = new JSONObject(s.hasNext() ? s.next() : "{}");
        ok = r.optBoolean("ok"); err = r.optString("error", "");
        if (ok) {
          long exp = r.getLong("expires_at");
          long nowWall = System.currentTimeMillis();
          long nowBoot = SystemClock.elapsedRealtime();
          String mac = SecureLicenseStore.mac(c, code, String.valueOf(exp), String.valueOf(nowWall), String.valueOf(nowBoot));
          SecureLicenseStore.prefs(c).edit()
              .putString("code", code)
              .putLong("exp", exp)
              .putLong("last_ok", nowWall)
              .putLong("last_ok_boot", nowBoot)
              .putString("mac", mac)
              .apply();
        }
      } catch (Exception e) {
        ok = hasValidLocalSession(c);
        err = ok ? "" : "network";
      }
      writeInfo();
      final boolean fo = ok; final String fe = err;
      new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> cb.done(fo, fe));
    }).start();
  }
}
