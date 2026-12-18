#!/bin/bash
cd /workspaces/androidtv || exit 1
FILES=$(ls diag*.txt font*.txt info*.txt iptv_debug.txt 2>/dev/null)
[ -z "$FILES" ] && echo "ما في ملفات للحذف" && exit 0
git rm -q --ignore-unmatch $FILES
rm -f $FILES
echo "تم حذف:"
echo "$FILES"
