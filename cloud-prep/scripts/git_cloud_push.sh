#!/usr/bin/env bash
# 云端提交并回推“代码与配置”到新分支（不碰 main），大文件由 .gitignore 排除。未在云端验证过。
# 用法：bash cloud-prep/scripts/git_cloud_push.sh "提交说明"
set -euo pipefail

MSG="${1:?用法: $0 \"提交说明\"}"
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "${REPO_ROOT}"

BRANCH="cloud/$(date +%Y%m%d)"
git checkout -B "${BRANCH}"
git add -A

# 防误提交：拦截超过 5MB 的暂存文件与常见密钥文件
LIMIT=$((5 * 1024 * 1024))
bad=0
while IFS= read -r f; do
  [ -f "$f" ] || continue
  size=$(stat -c %s "$f")
  if [ "${size}" -gt "${LIMIT}" ]; then echo "[拒绝] 文件过大(>5MB): $f"; bad=1; fi
  case "$f" in *.pem|*id_rsa*|*id_ed25519*|*.env|*token*) echo "[拒绝] 疑似密钥: $f"; bad=1;; esac
done < <(git diff --cached --name-only)
if [ "${bad}" -ne 0 ]; then
  git reset -q
  echo "已取消暂存。请把大文件放进 .gitignore 或移到数据盘备份，再重试。"; exit 1
fi

git commit -m "${MSG}" || { echo "没有可提交的改动"; exit 0; }
git push -u origin "${BRANCH}"
echo "已推送到分支 ${BRANCH}。回到本地电脑：git fetch && git merge origin/${BRANCH}（或开 PR 审核）"
