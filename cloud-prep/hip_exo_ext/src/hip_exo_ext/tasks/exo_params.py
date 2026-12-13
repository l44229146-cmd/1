"""外骨骼与使用者参数占位。

所有 None 均为 TODO：必须由团队/设备方给出真实数值后再填写，
本文件不包含任何真实设备数据。纯 Python，不依赖 Isaac Sim，可直接 import 检查。
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ExoDeviceParams:
    # TODO(设备方确认)：以下全部是占位，None 表示未知
    assisted_joint_names: tuple[str, ...] = ("left_hip_pitch", "right_hip_pitch")  # TODO: 目前按官方 H1 关节名占位
    torque_limit_nm: float | None = None  # TODO: 峰值力矩上限
    torque_rate_limit_nm_s: float | None = None  # TODO: 力矩变化率上限
    control_freq_hz: float | None = None  # TODO: 实机控制频率（决定 decimation）
    action_delay_s: float | None = None  # TODO: 指令到力矩的延迟
    sensor_noise_std: dict[str, float] = field(default_factory=dict)  # TODO: 各传感器噪声（IMU/编码器）
    safety_limits: dict[str, float] = field(default_factory=dict)  # TODO: 关节角/角速度等安全限制

    def require(self, name: str) -> float:
        value = getattr(self, name)
        if value is None:
            raise ValueError(f"外骨骼参数 {name} 尚未确认（TODO），请先填写 exo_params.py")
        return value


# 连续个体参数：每个 episode 重置时在 [low, high] 内连续采样。
# 范围只是"接口示例"，不代表任何真实人群统计，需要团队依据数据来源确定。
SUBJECT_PARAM_RANGES: dict[str, tuple[float, float]] = {
    "body_mass_scale": (0.8, 1.2),  # TODO: 来源待确认
    "leg_length_scale": (0.9, 1.1),  # TODO: 来源待确认
    "joint_friction_scale": (0.5, 1.5),  # TODO: 来源待确认
    "strength_scale": (0.7, 1.3),  # TODO: 来源待确认
    "preferred_speed_mps": (0.6, 1.4),  # TODO: 来源待确认
}

EXO = ExoDeviceParams()
