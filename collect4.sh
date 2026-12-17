cd /workspaces/androidtv
{
echo "=== qr in src"; grep -rIln "qrcodegen\|qr_" src | head
echo "=== qr in java"; grep -rIln -i "qrcode\|zxing" androidtv/app/src androidtv/app/build.gradle | head
echo "=== gradle deps"; grep -n "implementation" androidtv/app/build.gradle | head -20
echo "=== phone pairing"; grep -rIn -i "pair\|from your phone\|scan the" src --include=*.c --include=*.h | head -15
echo "=== xtream ui"; grep -rIn -i "xtream" src --include=*.c | head -15
echo "=== m3u"; grep -rIn -i "m3u" src --include=*.c | head -15
echo "=== java files"; ls androidtv/app/src/main/java/app/stremioorigin/tv
} > info2.txt
echo تم