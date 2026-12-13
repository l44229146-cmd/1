#!/usr/bin/env bash
# 云端环境检查（只读，不安装任何东西）。未在 GPU 实例上验证过。
# 用法：bash cloud-prep/scripts/check_env.sh
set -euo pipefail

ok() { echo "[ OK ] $*"; }
warn() { echo "[WARN] $*"; }
fail() { echo "[FAIL] $*"; FAILED=1; }
FAILED=0

echo "== 系统 =="
. /etc/os-release 2>/dev/null && echo "OS: ${PRETTY_NAME:-unknown}"
GLIBC_VER=$(ldd --version 2>/dev/null | head -n1 | grep -oE '[0-9]+\.[0-9]+$' || true)
echo "GLIBC: ${GLIBC_VER:-unknown}（Isaac Sim pip 包要求 >= 2.35）"
if [ -n "${GLIBC_VER}" ] && [ "$(printf '%s\n2.35\n' "${GLIBC_VER}" | sort -V | head -n1)" != "2.35" ]; then
  fail "GLIBC 低于 2.35"
fi
echo "内存(GB): $(free -g | awk '/Mem:/{print $2}')（官方建议 >= 32）"
echo "磁盘:"; df -h / /root/autodl-tmp 2>/dev/null || df -h /

echo "== GPU / 驱动 =="
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
  DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1)
  # Isaac Lab 官方文档建议 Linux 驱动 >= 580.65.06
  if [ "$(printf '%s\n580.65.06\n' "${DRV}" | sort -V | head -n1)" != "580.65.06" ]; then
    warn "驱动 ${DRV} 低于官方建议的 580.65.06；可能仍可运行，但未经官方验证，见清单故障排查"
  else
    ok "驱动版本满足官方建议"
  fi
else
  fail "找不到 nvidia-smi：确认实例是 GPU 实例且已开机（无卡模式没有 GPU）"
fi

echo "== CUDA / Python =="
command -v nvcc >/dev/null 2>&1 && nvcc --version | tail -n1 || warn "无 nvcc（pip 版 Isaac Sim 不强制需要系统 CUDA Toolkit）"
python3 --version || true
command -v conda >/dev/null 2>&1 && ok "conda 可用" || warn "未找到 conda（install_isaac.sh 需要 conda 或 uv）"

echo "== Vulkan（GUI/渲染需要；headless 训练通常不依赖）=="
if command -v vulkaninfo >/dev/null 2>&1; then
  vulkaninfo --summary 2>&1 | head -n 15 || warn "vulkaninfo 运行失败"
else
  warn "未安装 vulkaninfo（apt install vulkan-tools）；容器内能否使用 Vulkan 需实机确认"
fi
ls /usr/share/vulkan/icd.d /etc/vulkan/icd.d 2>/dev/null || warn "未发现 Vulkan ICD 文件"

echo "== 网络（访问官方源）=="
for url in https://pypi.nvidia.com https://github.com https://download.pytorch.org; do
  if curl -sI --max-time 10 "$url" >/dev/null; then ok "$url"; else warn "无法访问 $url（可能需要 AutoDL 学术加速，见清单）"; fi
done

if [ "${FAILED}" -ne 0 ]; then echo "检查未通过，请先处理 [FAIL] 项"; exit 1; fi
echo "检查完成（有 [WARN] 请人工评估）。"
