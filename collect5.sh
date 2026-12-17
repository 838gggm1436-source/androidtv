cd /workspaces/androidtv
{
echo "=== qr.h"; cut -c1-200 src/ui/qr.h
echo "=== qrcard funcs"; grep -n "^[a-z].*(" src/ui/qrcard.c | cut -c1-200 | head -20
echo "=== httpd routes"; grep -n "strcmp\|strncmp" src/core/httpd.c | cut -c1-160 | head -40
echo "=== httpd iptv"; grep -n -i "iptv\|xtream\|m3u\|commentary" src/core/httpd.c | cut -c1-200 | head -20
echo "=== iptv screen phone"; grep -n -i "phone\|qr\|httpd\|scan" src/screens/iptv.c | cut -c1-200 | head -20
echo "=== login qr"; grep -n -i "qr" src/screens/login.c | cut -c1-200 | head -10
} > info3.txt
echo تم