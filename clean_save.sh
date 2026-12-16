#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1

if [ -n "$(git ls-files -u)" ]; then
  echo "STOP: يوجد تعارض دمج"; git status --short; exit 1
fi

mkdir -p _archive
grep -qx '_archive/' .git/info/exclude 2>/dev/null || echo '_archive/' >> .git/info/exclude

shopt -s nullglob
for f in search_bundle.txt search_small.txt speed.txt subs.txt build.log \
         theme-context.txt androidtv-backup* *.bak src/screens/*.bak \
         fix_*.py fast_search.py index_search.py homeback.py vodcache.py vodui.py \
         syncconfirm.py synccrowd.py syncdiag.py syncgap.py apply_menus.py; do
  [ -e "$f" ] && mv -v --backup=numbered "$f" _archive/
done

git add -A
git diff --cached --quiet || git commit -m "${1:-Save changes $(date '+%F %H:%M')}" || exit 1
git push || { echo "فشل الرفع: أرسل هذه الرسالة"; exit 1; }
echo "تم الحفظ"
