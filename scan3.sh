{
echo "=== About ==="
grep -n "Report a bug\|What's new\|whatsnew\|__logs\|__whats\|logcard_open" src/screens/settings.c | cut -c1-230
echo; sed -n '225,260p' src/screens/settings.c | cut -c1-230
echo; echo "=== splash.c ==="
grep -n "play\|logo\|splashicon\|icon_draw\|asset" src/screens/splash.c | cut -c1-200 | head -40
echo; echo "=== android res ==="
find androidtv/app/src/main/res -type f | grep -v "/build/" | head -60
cat androidtv/app/src/main/res/values/styles.xml 2>/dev/null
cat androidtv/app/src/main/res/values/themes.xml 2>/dev/null
grep -n "theme\|Theme\|splash" androidtv/app/src/main/AndroidManifest.xml | cut -c1-200
echo; echo "=== profiles picker ==="
grep -rn "whos_\|profile_pick\|profiles_pick\|Who's watching\|Who is watching" src | cut -c1-220 | head -30
} > report3.txt 2>&1
