#!/usr/bin/env bash
# 安装 Isaac Sim（pip）+ Isaac Lab（源码）。未在 GPU 实例上验证过。
# 命令来源：Isaac Lab v2.3.x 官方 pip 安装文档
#   https://isaac-sim.github.io/IsaacLab/v2.3.2/source/setup/installation/pip_installation.html
# 版本组合（待用户确认，见 docs/03_待确认事项.md）：Isaac Lab v2.3.2 / Isaac Sim 5.1.0 / Python 3.11 / torch 2.7.0+cu128
# 可用环境变量覆盖：ISAACLAB_TAG ENV_NAME INSTALL_DIR
set -euo pipefail

ISAACLAB_TAG="${ISAACLAB_TAG:-v2.3.2}"
ENV_NAME="${ENV_NAME:-env_isaaclab}"
INSTALL_DIR="${INSTALL_DIR:-/root/autodl-tmp}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXT_DIR="$(cd "${SCRIPT_DIR}/../hip_exo_ext" && pwd)"

echo ">> 将安装到 ${INSTALL_DIR}（建议数据盘，系统盘较小）；Isaac Lab 标签 ${ISAACLAB_TAG}"
read -r -p "确认继续？[y/N] " ans
[ "${ans}" = "y" ] || { echo "已取消"; exit 1; }

command -v conda >/dev/null 2>&1 || { echo "未找到 conda，请先安装 Miniconda 或改用官方文档的 uv 方式"; exit 1; }
# shellcheck disable=SC1091
source "$(conda info --base)/etc/profile.d/conda.sh"

echo ">> 1/6 系统依赖（官方文档：cmake build-essential）"
apt-get update && apt-get install -y cmake build-essential git

echo ">> 2/6 创建 Python 3.11 环境（Isaac Sim 5.x 要求 3.11，不要用镜像自带的 3.12）"
conda env list | grep -q "^${ENV_NAME} " || conda create -y -n "${ENV_NAME}" python=3.11
conda activate "${ENV_NAME}"
pip install --upgrade pip

echo ">> 3/6 安装 Isaac Sim 5.1.0 与 CUDA 版 PyTorch（官方命令）"
pip install "isaacsim[all,extscache]==5.1.0" --extra-index-url https://pypi.nvidia.com
pip install -U torch==2.7.0 torchvision==0.22.0 --index-url https://download.pytorch.org/whl/cu128

echo ">> 4/6 克隆 Isaac Lab ${ISAACLAB_TAG}"
mkdir -p "${INSTALL_DIR}"
cd "${INSTALL_DIR}"
[ -d IsaacLab ] || git clone --branch "${ISAACLAB_TAG}" https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab

echo ">> 5/6 安装 Isaac Lab 扩展与学习框架（官方：./isaaclab.sh --install）"
./isaaclab.sh --install

echo ">> 6/6 安装本项目外部扩展（可编辑模式）"
pip install -e "${EXT_DIR}"

echo "安装步骤结束。首次运行 Isaac Sim 会提示接受 NVIDIA Omniverse EULA，并下载扩展（官方称可能超过 10 分钟）。"
echo "下一步：conda activate ${ENV_NAME} && bash ${SCRIPT_DIR}/verify_minimal.sh"
