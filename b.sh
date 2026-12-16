#!/usr/bin/env bash
cd /workspaces/androidtv || exit 1
step(){ echo "▶ $1"; shift; if ! "$@" > build.log 2>&1; then echo "❌ فشلت هذه الخطوة، آخر الأسطر:"; tail -25 build.log; exit 1; fi; }
step "بناء C (arm64)" bash tools/build.sh atv-arm64
step "بناء C (armv7)" bash tools/build.sh atv-armv7
step "بناء APK" bash tools/androidtv/apk.sh debug
echo "✅ تم البناء:"; ls -la dist/*.apk
