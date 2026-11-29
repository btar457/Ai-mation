#!/bin/bash
# يولّد اللقطات بالتتابع ويتوقف عند نفاد الحصة
cd "$(dirname "$0")/.."
for id in "$@"; do
  [ -f clips/$id.mp4 ] && continue
  out=$(timeout 900 python3 scripts/gen_clip.py $id 2>&1)
  echo "$out" | grep -E "ok" ; echo "$out" | grep -iE "exceeded|quota|Error" | head -2 | sed "s/^/ERR $id: /"
  echo "$out" | grep -qiE "exceeded|quota" && break
done
echo DONE
