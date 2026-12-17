package app.stremioorigin.tv;

import android.content.Context;
import android.content.SharedPreferences;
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
      long exp = c.getSharedPreferences("lic", 0).getLong("exp", 0);
      java.io.File d = new java.io.File(c.getFilesDir(), "data"); d.mkdirs();
      try (java.io.FileOutputStream o = new java.io.FileOutputStream(new java.io.File(d, "license.txt"))) {
        o.write((exp + "\n" + iptvExp + "\n").getBytes("UTF-8"));
      }
    } catch (Exception e) { }
  }
  public static void setIptv(String e) { iptvExp = e == null ? "" : e; writeInfo(); }

  public static String saved(Context c) {
    return c.getSharedPreferences("lic", 0).getString("code", null);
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
        if (ok) c.getSharedPreferences("lic", 0).edit()
            .putString("code", code)
            .putLong("exp", r.getLong("expires_at"))
            .putLong("last_ok", System.currentTimeMillis()).apply();
      } catch (Exception e) {
        SharedPreferences p = c.getSharedPreferences("lic", 0);
        long now = System.currentTimeMillis();
        if (p.getLong("exp", 0) > now && now - p.getLong("last_ok", 0) < 2 * 86400000L) {
          ok = true; err = "";
        }
      }
      writeInfo();
      final boolean fo = ok; final String fe = err;
      new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> cb.done(fo, fe));
    }).start();
  }
}