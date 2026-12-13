"""列出已注册的 HipExo 任务（只检查 import 与注册；需在 Isaac Lab 的 python 环境中运行）。未在 GPU 上验证。"""

from isaaclab.app import AppLauncher

app = AppLauncher(headless=True).app

import gymnasium as gym

import hip_exo_ext  # noqa: F401  # 触发 gym 注册

ids = [s for s in gym.registry if s.startswith("HipExo-")]
print("已注册任务:", ids)
assert ids, "未找到 HipExo 任务"
app.close()
