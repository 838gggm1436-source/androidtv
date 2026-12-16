#!/bin/bash
OUT=subs_report2.txt
: > "$OUT"
sec(){ printf "\n\n==================== %s ====================\n" "$1" >> "$OUT"; }
EXC=(--exclude-dir=.git --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.gradle --exclude-dir=third_party --exclude-dir=i18n --exclude-dir=_archive --exclude-dir=flags --exclude=*.png --exclude=*.json --exclude=*.bak --exclude=*report*)

sec "A) FILES (src, c/h/java)"
grep -rliE "subtitle|subs|sub_|cue|seek" "${EXC[@]}" src androidtv/app/src --include=*.c --include=*.h --include=*.java 2>/dev/null >> "$OUT"

sec "B) video_atv.c (subtitle + seek parts)"
f=$(find . -name 'video_atv.c' -not -path './_archive/*' | head -1)
echo "FILE: $f" >> "$OUT"
grep -nE "sub|text|seek|select|track|cue" "$f" | head -150 >> "$OUT"

sec "C) SUBTITLE CODE (src, first 250 lines of each)"
for f in $(grep -rliE "subtitle|sub_load|sub_draw|ass_|pgs" "${EXC[@]}" src --include=*.c --include=*.h 2>/dev/null | head -6); do
  echo -e "\n----- $f -----" >> "$OUT"; grep -nE "seek|pos|reset|clear|sub_|subs_|track|select|cur" "$f" | head -120 >> "$OUT"
done

sec "D) JAVA: select / seek / track calls"
grep -rnE "VideoPlane\.(select|seek|load|tracks|current)|onTracksChanged|setTrackTypeDisabled" "${EXC[@]}" androidtv/app/src --include=*.java 2>/dev/null | head -60 >> "$OUT"

sec "E) report3.txt (tail)"
tail -120 report3.txt >> "$OUT" 2>&1

echo "DONE: $(wc -l < "$OUT") lines"
