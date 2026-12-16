#!/bin/bash
OUT=subs_report.txt
: > "$OUT"
sec(){ printf "\n\n==================== %s ====================\n" "$1" >> "$OUT"; }
EXC=(--exclude-dir=.git --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.gradle --exclude-dir=third_party --exclude=*.png --exclude=*.jpg --exclude=*.tar* --exclude=*.bundle --exclude=*.jar --exclude=*.so --exclude=*.apk --exclude=subs_report.txt --exclude=report*.txt)
KEY='subtitle|subtitles|TextRenderer|SubtitleView|CaptionStyle|onCues|setPreferredTextLanguage|TrackSelection|TrackSelector|SubtitleConfiguration|WebVTT|\.srt|\.vtt|TEXT_TRACK|C\.TRACK_TYPE_TEXT|setTrackTypeDisabled|seekTo|onTracksChanged|onPositionDiscontinuity|opensubtitles'

sec "1) ENV"
{ date; uname -a; git rev-parse --abbrev-ref HEAD; git log --oneline -15; git status --short | head -30; } >> "$OUT" 2>&1

sec "2) TREE (depth 3)"
find . -maxdepth 3 -not -path './.git*' -not -path './node_modules*' -not -path './dist*' | sort | head -300 >> "$OUT"

sec "3) README (first 80 lines)"
head -80 README.md >> "$OUT" 2>&1

sec "4) BUILD / DEPENDENCIES"
for f in $(find . -maxdepth 4 \( -name 'build.gradle*' -o -name 'libs.versions.toml' -o -name 'package.json' -o -name 'AndroidManifest.xml' -o -name 'settings.gradle*' \) -not -path './node_modules/*' -not -path './dist/*' | head -15); do
  echo -e "\n----- $f -----" >> "$OUT"; head -150 "$f" >> "$OUT"
done

sec "5) PLAYER LIBRARY (exoplayer/media3/vlc/mpv)"
grep -rniE "exoplayer|media3|libvlc|mpv|ijkplayer" "${EXC[@]}" . 2>/dev/null | grep -iE "implementation|dependency|version|import" | head -40 >> "$OUT"

sec "6) FILES MENTIONING SUBTITLES"
grep -rliE "$KEY" "${EXC[@]}" . 2>/dev/null | head -40 >> "$OUT"

sec "7) KEYWORD LINES (with line numbers)"
grep -rnE "$KEY" "${EXC[@]}" . 2>/dev/null | head -400 >> "$OUT"

sec "8) FULL CONTENT OF TOP RELEVANT FILES"
for f in $(grep -rliE "SubtitleView|TextRenderer|TrackSelect|SubtitleConfiguration|setPreferredTextLanguage|onCues" "${EXC[@]}" . 2>/dev/null | grep -vE '\.(md|txt|json|lock)$' | head -8); do
  echo -e "\n----- $f -----" >> "$OUT"; head -400 "$f" >> "$OUT"
done

sec "9) PATCHES"
ls -la patches 2>/dev/null >> "$OUT"
grep -rlE "$KEY" patches 2>/dev/null | head -10 | while read p; do echo -e "\n----- $p -----" >> "$OUT"; head -250 "$p" >> "$OUT"; done

sec "10) DEBUG FILES"
tail -80 iptv_debug.txt >> "$OUT" 2>&1

echo "DONE: $(wc -l < "$OUT") lines, $(du -h "$OUT" | cut -f1)"
