#!/usr/bin/env bash
# 云端首次配置 Git：生成专用 SSH key（私钥只留在云端，永不入库），并打印公钥供你添加为 GitHub Deploy key。
# 未在云端验证过。用法：bash cloud-prep/scripts/git_cloud_setup.sh "你的名字" "你的邮箱"
set -euo pipefail

NAME="${1:?用法: $0 \"名字\" \"邮箱\"}"
EMAIL="${2:?用法: $0 \"名字\" \"邮箱\"}"
KEY="${HOME}/.ssh/id_ed25519_autodl"

git config --global user.name "${NAME}"
git config --global user.email "${EMAIL}"

mkdir -p "${HOME}/.ssh" && chmod 700 "${HOME}/.ssh"
if [ ! -f "${KEY}" ]; then
  ssh-keygen -t ed25519 -C "autodl-$(date +%Y%m%d)" -f "${KEY}" -N ""
fi

# 只对 github.com 使用该 key
if ! grep -q "id_ed25519_autodl" "${HOME}/.ssh/config" 2>/dev/null; then
  printf 'Host github.com\n  IdentityFile %s\n  IdentitiesOnly yes\n' "${KEY}" >> "${HOME}/.ssh/config"
  chmod 600 "${HOME}/.ssh/config"
fi

echo "======== 下面是【公钥】，可以复制（不要复制私钥 ${KEY}）========"
cat "${KEY}.pub"
echo "================================================================"
echo "到 GitHub 仓库 Settings -> Deploy keys -> Add deploy key，粘贴公钥；"
echo "需要回推提交就勾选 Allow write access。租期结束后在同一页面删除该 key。"
echo "然后测试：ssh -T git@github.com （首次会询问主机指纹，请核对 GitHub 官方公布的指纹后输入 yes）"
