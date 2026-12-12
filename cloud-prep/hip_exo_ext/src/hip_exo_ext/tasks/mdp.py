"""自定义 MDP 项：个体参数随机化、外骨骼力矩动作、观测、奖励、终止。

全部为骨架，未在 Isaac Sim 上运行验证；接口写法参照 Isaac Lab v2.x 官方
isaaclab.envs.mdp 与 locomotion/velocity/mdp。
"""

from __future__ import annotations

import torch
from typing import TYPE_CHECKING

from isaaclab.envs.mdp import *  # noqa: F401,F403
from isaaclab.envs.mdp.actions.actions_cfg import JointEffortActionCfg
from isaaclab.envs.mdp.actions.joint_actions import JointEffortAction
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass
from isaaclab_tasks.manager_based.locomotion.velocity.mdp import *  # noqa: F401,F403

from .exo_params import EXO, SUBJECT_PARAM_RANGES

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedRLEnv

SUBJECT_PARAM_NAMES = tuple(SUBJECT_PARAM_RANGES.keys())


# ---------------------------------------------------------------- 个体参数随机化
def randomize_subject_params(env: ManagerBasedRLEnv, env_ids: torch.Tensor | None):
    """reset 事件：为每个环境连续采样个体参数，存入 env.subject_params [num_envs, K]。

    TODO: 目前只“采样并保存”。把参数真正作用到模型（质量/肢长缩放、关节摩擦、力量上限）
    需要根据最终使用的人体模型实现，并在 GPU 上验证。
    """
    if not hasattr(env, "subject_params"):
        env.subject_params = torch.zeros(env.num_envs, len(SUBJECT_PARAM_NAMES), device=env.device)
    if env_ids is None:
        env_ids = torch.arange(env.num_envs, device=env.device)
    for k, name in enumerate(SUBJECT_PARAM_NAMES):
        low, high = SUBJECT_PARAM_RANGES[name]
        env.subject_params[env_ids, k] = torch.empty(len(env_ids), device=env.device).uniform_(low, high)


# ---------------------------------------------------------------- 外骨骼辅助力矩接口
class ExoHipTorqueAction(JointEffortAction):
    """策略输出归一化辅助力矩 [-1,1]，按设备上限换算并限幅/限变化率，作为关节力矩目标。

    TODO(GPU 验证)：官方 H1 髋关节是 ImplicitActuator 的 PD 位置控制，需确认 effort target
    在隐式执行器下是否作为前馈力矩叠加；若不是，需改用自定义执行器或其他力矩写入路径。
    """

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self._max_torque = EXO.require("torque_limit_nm")
        self._rate = EXO.torque_rate_limit_nm_s  # None 表示暂不限变化率
        self._prev = torch.zeros_like(self._raw_actions)

    def process_actions(self, actions: torch.Tensor):
        self._raw_actions[:] = actions
        torque = torch.clamp(actions, -1.0, 1.0) * self._max_torque
        if self._rate is not None:
            step = self._rate * self._env.step_dt
            torque = torch.clamp(torque, self._prev - step, self._prev + step)
        self._prev = torque
        self._processed_actions = torque

    def reset(self, env_ids=None):
        super().reset(env_ids)
        self._prev[env_ids] = 0.0


@configclass
class ExoHipTorqueActionCfg(JointEffortActionCfg):
    class_type: type = ExoHipTorqueAction
    asset_name: str = "robot"
    joint_names: list[str] = list(EXO.assisted_joint_names)


# ---------------------------------------------------------------- 观测
# 真实可得：骨盆 IMU（角速度、重力方向）、髋编码器（角度/角速度）、上一步动作。
# base_ang_vel / projected_gravity / last_action 复用官方 mdp。
def hip_joint_pos(env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    return env.scene[asset_cfg.name].data.joint_pos[:, asset_cfg.joint_ids]


def hip_joint_vel(env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    return env.scene[asset_cfg.name].data.joint_vel[:, asset_cfg.joint_ids]


def subject_params_obs(env: ManagerBasedRLEnv) -> torch.Tensor:
    """仿真特权：仅用于 critic / teacher，部署时不可得。"""
    if not hasattr(env, "subject_params"):
        return torch.zeros(env.num_envs, len(SUBJECT_PARAM_NAMES), device=env.device)
    return env.subject_params


# ---------------------------------------------------------------- 奖励 / 终止（占位）
def exo_torque_l2(env: ManagerBasedRLEnv, action_name: str = "exo_hip_torque") -> torch.Tensor:
    """辅助力矩平方惩罚（占位，权重由 env_cfg 设置）。"""
    return torch.sum(torch.square(env.action_manager.get_term(action_name).processed_actions), dim=1)


def exo_torque_rate_l2(env: ManagerBasedRLEnv, action_name: str = "exo_hip_torque") -> torch.Tensor:
    """力矩平滑性占位：TODO 需要保存上一步力矩，目前返回 0。"""
    return torch.zeros(env.num_envs, device=env.device)


def hip_joint_limit_violation(env: ManagerBasedRLEnv, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """终止占位：TODO 使用 EXO.safety_limits 的真实限制；目前恒为 False。"""
    return torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
