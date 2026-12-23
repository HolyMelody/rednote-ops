#!/usr/bin/env bash
cd "/d/RedNoteOps/30_数据/竞品仓库镜像" || exit 1
for repo in jiaofu-ziliaobao-skill ppt-skill-v3-codex-editable ppt-skill-v4-editable xhs-notes-skill; do
  echo "##### $repo"
  find "$repo/输入资料" "$repo/输出项目" "$repo/PPT输出" "$repo/主题库" -maxdepth 4 -not -path '*/.git*' 2>/dev/null | head -60
  echo "----- skill-core"
  find "$repo/.skill" -maxdepth 2 -not -path '*/.git*' 2>/dev/null | head -40
done
