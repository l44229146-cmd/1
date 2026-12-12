#!/usr/bin/env bash
# 结果备份：把日志/权重/结果打包到数据盘并生成下载命令。不会上传到任何第三方。
# 未在 GPU 实例上验证过。用法：bash cloud-prep/scripts/backup_results.sh [项目目录]
set -euo pipefail

PROJECT_DIR="${1:-$(pwd)}"
LAB_DIR="${LAB_DIR:-/root/autodl-tmp/IsaacLab}"
BACKUP_ROOT="${BACKUP_ROOT:-/root/autodl-tmp/backups}"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT="${BACKUP_ROOT}/results_${STAMP}.tar.gz"

mkdir -p "${BACKUP_ROOT}"
paths=()
for p in "${LAB_DIR}/logs" "${PROJECT_DIR}/results" "${PROJECT_DIR}/outputs" "${PROJECT_DIR}/logs"; do
  [ -e "$p" ] && paths+=("$p")
done
[ "${#paths[@]}" -gt 0 ] || { echo "没有找到 logs/results/outputs 目录，无需备份"; exit 0; }

echo ">> 打包：${paths[*]}"
tar -czf "${OUT}" "${paths[@]}"
sha256sum "${OUT}" | tee "${OUT}.sha256"
ls -lh "${OUT}"

cat <<EOF

下载到本地（在你自己的电脑上执行；主机/端口以 AutoDL 控制台 SSH 登录信息为准，下面是占位符）：
  scp -P <端口> root@<主机>:${OUT} .
  rsync -avP -e "ssh -p <端口>" root@<主机>:${OUT} .
也可用 AutoDL 网盘/文件存储或 JupyterLab 文件浏览器下载。

关机前检查：确认本地已收到 ${OUT} 并校验 sha256。
提醒：AutoDL 实例连续关机约 15 天可能被释放（以平台当前规则为准），务必在此之前下载备份。
EOF
