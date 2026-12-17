p = "androidtv/app/src/main/java/app/stremioorigin/tv/LicenseActivity.java"
t = open(p, encoding="utf-8").read()
if "NO_EXTRACT_UI" in t:
    print("معدّل مسبقاً")
else:
    t = t.replace("box.setSingleLine(true);",
        "box.setSingleLine(true);\n        box.setImeOptions(android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI);")
    t = t.replace("box.setText(s);",
        "box.setVisibility(View.GONE);\n            btn.setVisibility(View.GONE);\n            box.setText(s);")
    t = t.replace("show(arabic(err), Color.RED);",
        "show(arabic(err), Color.RED);\n                            box.setVisibility(View.VISIBLE);\n                            btn.setVisibility(View.VISIBLE);\n                            box.requestFocus();")
    open(p, "w", encoding="utf-8").write(t)
    print("تم التعديل")