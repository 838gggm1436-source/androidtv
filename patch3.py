p = "src/screens/settings.c"
t = open(p, encoding="utf-8").read()
old = 'text_draw("F1", tx, ty, 46, 800'
new = 'text_draw("F1 | Mustafa Hassan", tx, ty, 46, 800'
if t.count(old) == 1:
    open(p, "w", encoding="utf-8").write(t.replace(old, new))
    print("تم")
else:
    print("خطأ:", t.count(old))