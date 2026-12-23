#!/usr/bin/env bash
cd "/d/RedNoteOps/30_数据/竞品仓库镜像" || exit 1
for d in */ ; do
  n=${d%/}
  [ "$n" = "_meta" ] && continue
  c=$(find "$d" -type f -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l)
  echo "== $n files=$c"
  find "$d" -maxdepth 2 -not -path '*/.git*' -not -path '*/node_modules*' | sed "s|^$d||" | grep -v '^$' | head -16
done
