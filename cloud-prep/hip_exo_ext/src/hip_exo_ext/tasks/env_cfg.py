"""髋部外骨骼辅助任务环境配置（骨架，未在 GPU / Isaac Sim 上验证）。

继承 Isaac Lab 官方 H1 locomotion 配置（Isaac-Velocity-Rough-H1-v0 的 H1RoughEnvCfg）：
- 人体模型：目前用官方 H1 人形机器人占位。它不是人体肌骨模型，仅用于打通流程；
  TODO: 团队确认人体/外骨骼模型来源后替换 scene.robot。
- 观测分两组：policy = 真实可获得传感器；critic = policy + 仿真特权量（非对称 actor-critic，
  rsl_rl 包装器识别 "critic" 组，后续可作为 teacher-student 蒸馏的 teacher 输入）。
"""

import isaaclab.sim as sim_utils  # noqa: F401
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.utils import configclass
from isaaclab.utils.noise import AdditiveUniformNoiseCfg as Unoise
from isaaclab_tasks.manager_based.locomotion.velocity.config.h1.rough_env_cfg import H1RoughEnvCfg

from . import mdp
from .exo_params import EXO
from .terrains import STAIRS_TERRAINS_CFG

HIP_PITCH = SceneEntityCfg("robot", joint_names=list(EXO.assisted_joint_names))


@configclass
class HipExoObservationsCfg:
    @configclass
    class PolicyCfg(ObsGroup):
        """真实设备可得：骨盆 IMU + 髋编码器 + 指令 + 上一步动作。噪声幅度为 TODO（应取自设备标定）。"""

        base_ang_vel = ObsTerm(func=mdp.base_ang_vel, noise=Unoise(n_min=-0.2, n_max=0.2))  # TODO 噪声
        projected_gravity = ObsTerm(func=mdp.projected_gravity, noise=Unoise(n_min=-0.05, n_max=0.05))  # TODO 噪声
        velocity_commands = ObsTerm(func=mdp.generated_commands, params={"command_name": "base_velocity"})
        hip_pos = ObsTerm(func=mdp.hip_joint_pos, params={"asset_cfg": HIP_PITCH}, noise=Unoise(n_min=-0.01, n_max=0.01))
        hip_vel = ObsTerm(func=mdp.hip_joint_vel, params={"asset_cfg": HIP_PITCH}, noise=Unoise(n_min=-0.5, n_max=0.5))
        actions = ObsTerm(func=mdp.last_action)

        def __post_init__(self):
            self.enable_corruption = True
            self.concatenate_terms = True

    @configclass
    class CriticCfg(ObsGroup):
        """仿真特权：无噪声、含真实世界不可得的量。仅训练期使用。"""

        base_lin_vel = ObsTerm(func=mdp.base_lin_vel)
        base_ang_vel = ObsTerm(func=mdp.base_ang_vel)
        projected_gravity = ObsTerm(func=mdp.projected_gravity)
        velocity_commands = ObsTerm(func=mdp.generated_commands, params={"command_name": "base_velocity"})
        joint_pos = ObsTerm(func=mdp.joint_pos_rel)
        joint_vel = ObsTerm(func=mdp.joint_vel_rel)
        actions = ObsTerm(func=mdp.last_action)
        subject_params = ObsTerm(func=mdp.subject_params_obs)
        height_scan = ObsTerm(
            func=mdp.height_scan,
            params={"sensor_cfg": SceneEntityCfg("height_scanner")},
            clip=(-1.0, 1.0),
        )

        def __post_init__(self):
            self.enable_corruption = False
            self.concatenate_terms = True

    policy: PolicyCfg = PolicyCfg()
    critic: CriticCfg = CriticCfg()


@configclass
class HipExoEnvCfg(H1RoughEnvCfg):
    observations: HipExoObservationsCfg = HipExoObservationsCfg()

    def __post_init__(self):
        super().__post_init__()
        # 外骨骼辅助力矩动作：追加在官方 joint_pos 动作之后
        self.actions.exo_hip_torque = mdp.ExoHipTorqueActionCfg()
        # 个体参数：每次 reset 连续采样
        self.events.subject_params = EventTerm(func=mdp.randomize_subject_params, mode="reset")
        # 奖励占位：权重为 TODO，需结合研究指标（机械功代理、力矩平滑、稳定性）设计
        self.rewards.exo_torque = RewTerm(func=mdp.exo_torque_l2, weight=-1.0e-3)
        self.rewards.exo_torque_rate = RewTerm(func=mdp.exo_torque_rate_l2, weight=-1.0e-3)
        # 终止占位
        self.terminations.hip_limit = DoneTerm(func=mdp.hip_joint_limit_violation, params={"asset_cfg": HIP_PITCH})
        # TODO: decimation 应与 EXO.control_freq_hz 一致；EXO.action_delay_s 的延迟建模尚未实现
        # TODO: self.events 中尚无外骨骼传感器噪声/偏置随机化


@configclass
class HipExoStairsEnvCfg(HipExoEnvCfg):
    """楼梯 + 平地混合地形，保留地形课程与 height_scanner（仅 critic 使用）。"""

    def __post_init__(self):
        super().__post_init__()
        self.scene.terrain.terrain_generator = STAIRS_TERRAINS_CFG


@configclass
class HipExoFlatEnvCfg(HipExoEnvCfg):
    """平地：与官方 H1FlatEnvCfg 做法一致，去掉高度扫描与地形课程。"""

    def __post_init__(self):
        super().__post_init__()
        self.scene.terrain.terrain_type = "plane"
        self.scene.terrain.terrain_generator = None
        self.scene.height_scanner = None
        self.observations.critic.height_scan = None
        self.curriculum.terrain_levels = None
