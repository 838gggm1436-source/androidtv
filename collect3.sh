cd /workspaces/androidtv
J=androidtv/app/src/main/java/app/stremioorigin/tv
{
echo "=== dataDir"; grep -rn "dataDir" src | head -8
echo "=== expires"; grep -rn "expires" src | head -8
echo "=== XtreamClient"; sed -n '50,75p' $J/XtreamClient.java
echo "=== plat_atv"; sed -n '170,195p' src/platform/androidtv/plat_atv.c
echo "=== update_current"; grep -n "update_current" src/screens/settings.c | head -5
echo "=== patch3"; grep -n "Mustafa" src/screens/settings.c
} > info.txt
echo تم