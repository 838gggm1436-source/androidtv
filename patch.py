import re
d = "androidtv/app/src/main/"
j = d + "java/app/stremioorigin/tv/"

m = open(j + "MainActivity.java", encoding="utf-8").read()
key = "protected void onCreate(Bundle savedInstanceState) {"
gate = """
        if (!getIntent().getBooleanExtra("lic_ok", false)) {
            super.onCreate(savedInstanceState);
            android.content.Intent g = new android.content.Intent(this, LicenseActivity.class);
            g.putExtra("next", new android.content.Intent(getIntent()));
            startActivity(g);
            finish();
            return;
        }"""
if "lic_ok" in m:
    print("MainActivity: معدّل مسبقاً")
elif m.count(key) != 1:
    print("خطأ: لم أجد onCreate بشكل فريد")
else:
    m = m.replace(key, key + gate)
    open(j + "MainActivity.java", "w", encoding="utf-8").write(m)
    print("MainActivity: تم التعديل")

a = open(d + "AndroidManifest.xml", encoding="utf-8").read()
print("Manifest:", "جاهز" if "LicenseActivity" in a else "ينقصه LicenseActivity")

import os
print("LicenseActivity:", "موجود" if os.path.exists(j + "LicenseActivity.java") else "مفقود")
