#!/usr/bin/env bash
# 最小验证：先确认 PyTorch/CUDA，再跑官方 headless 训练示例（短）。未在 GPU 实例上验证过。
# 官方示例来源：Isaac Lab v2.3.x pip 安装文档 "Train a robot!" 一节。
# 用法：conda activate env_isaaclab && bash cloud-prep/scripts/verify_minimal.sh [Isaac Lab 目录]
set -euo pipefail

LAB_DIR="${1:-/root/autodl-tmp/IsaacLab}"
[ -d "${LAB_DIR}" ] || { echo "找不到 ${LAB_DIR}，请先运行 install_isaac.sh 或传入目录参数"; exit 1; }
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ">> 1/4 PyTorch / CUDA"
python - <<'PY'
import torch
print("torch", torch.__version__, "cuda", torch.version.cuda, "available", torch.cuda.is_available())
assert torch.cuda.is_available(), "CUDA 不可用"
print(torch.cuda.get_device_name(0))
PY

cd "${LAB_DIR}"
export OMNI_KIT_ACCEPT_EULA=YES   # 同意 NVIDIA Omniverse EULA，请先阅读官方文档链接中的协议

echo ">> 2/4 官方最小示例（headless 创建空场景；首次运行下载扩展可能很慢）"
# 官方文档的 create_empty.py 会一直运行直到 Ctrl+C，云端无显示器故加 --headless，
# 用 timeout 终止；退出码 124 表示“启动后一直运行到超时”，视为正常。
rc=0
timeout 600 ./isaaclab.sh -p scripts/tutorials/00_sim/create_empty.py --headless || rc=$?
if [ "${rc}" -ne 0 ] && [ "${rc}" -ne 124 ]; then
  echo "最小示例失败（退出码 ${rc}），请查看上方日志与清单中的故障排查"; exit "${rc}"
fi

echo ">> 3/4 官方 headless 训练示例（Ant，短跑 20 轮即停）"
./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/train.py --task=Isaac-Ant-v0 --headless --max_iterations 20

echo ">> 4/4 本项目任务注册检查（只检查 gym 注册，不训练；需先填写 exo_params.py 才能创建环境）"
./isaaclab.sh -p "${SCRIPT_DIR}/../hip_exo_ext/scripts/list_tasks.py"

echo "最小验证流程结束；请人工确认以上无 Traceback。"
