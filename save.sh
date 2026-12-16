#!/bin/bash
cd /workspaces/androidtv || exit 1
rm -f build-c.log build-c2.log bg-files.txt audio-lists-files.txt apk.log build.log build7.log deps.log deps7.log diag.txt fb-debug.zip fb-src.zip audio-fix-files.txt autosync-fix-files.txt
git add -A androidtv/app/src src assets tools
git add -u
git commit -m "${1:-update}" && git push
