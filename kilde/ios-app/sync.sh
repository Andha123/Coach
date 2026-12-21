#!/usr/bin/env bash
# Bygger Coach og kopierer alt iOS-appen trenger inn i Xcode-prosjektet:
#   bash ios-app/sync.sh        (fra kilde/)
# www/ = dist/web (med lib/ og fonts/ fra tools/vendor.js) + øvelsestegningene i ex/ fra roten av repoet.
set -euo pipefail
IOS="$(cd "$(dirname "$0")" && pwd)"
KILDE="$(cd "$IOS/.." && pwd)"
ROOT="$(cd "$KILDE/.." && pwd)"

cd "$KILDE"
[ -f vendor/lib/supabase.js ] || node tools/vendor.js
node build.js | tail -1

rm -rf "$IOS/www"
mkdir -p "$IOS/www"
cp -R dist/web/. "$IOS/www/"
# Service workeren brukes ikke i appen (alt ligger lokalt)
rm -f "$IOS/www/sw.js"
cp -R "$ROOT/ex" "$IOS/www/ex"

cd "$IOS"
[ -d node_modules ] || npm ci
npx cap sync ios
echo "Ferdig. Bygg i Xcode (Run), eller: xcodebuild -project ios/App/App.xcodeproj -scheme App -destination 'platform=iOS Simulator,name=iPhone 18 Pro' build"
