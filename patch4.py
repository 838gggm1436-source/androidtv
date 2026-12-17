J = "androidtv/app/src/main/java/app/stremioorigin/tv/"

def sub(path, old, new):
    t = open(path, encoding="utf-8").read()
    if "writeInfo" in t and path.endswith("LicenseManager.java") and old.startswith("public static String saved"):
        print(path, "معدّل مسبقاً"); return
    if t.count(old) != 1:
        print("خطأ:", path, t.count(old)); return
    open(path, "w", encoding="utf-8").write(t.replace(old, new))
    print("تم:", path)

L = J + "LicenseManager.java"
sub(L, "public static String saved(Context c) {", '''static Context appCtx;
  static String iptvExp = "";
  static synchronized void writeInfo() {
    try {
      Context c = appCtx; if (c == null) return;
      long exp = c.getSharedPreferences("lic", 0).getLong("exp", 0);
      java.io.File d = new java.io.File(c.getFilesDir(), "data"); d.mkdirs();
      try (java.io.FileOutputStream o = new java.io.FileOutputStream(new java.io.File(d, "license.txt"))) {
        o.write((exp + "\\n" + iptvExp + "\\n").getBytes("UTF-8"));
      }
    } catch (Exception e) { }
  }
  public static void setIptv(String e) { iptvExp = e == null ? "" : e; writeInfo(); }

  public static String saved(Context c) {''')
sub(L, "public static void check(Context c, String code, Callback cb) {",
    "public static void check(Context c, String code, Callback cb) {\n    appCtx = c.getApplicationContext();")
sub(L, "final boolean fo = ok; final String fe = err;",
    "writeInfo();\n      final boolean fo = ok; final String fe = err;")

sub(J + "XtreamClient.java", 'maxConn = str(ui, "max_connections");',
    'maxConn = str(ui, "max_connections"); LicenseManager.setIptv(expires);')