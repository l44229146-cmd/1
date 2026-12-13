import gymnasium as gym

from . import agents  # noqa: F401

# 注册方式参照 Isaac Lab 官方 locomotion/velocity/config/h1/__init__.py
gym.register(
    id="HipExo-Flat-v0",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": f"{__name__}.env_cfg:HipExoFlatEnvCfg",
        "rsl_rl_cfg_entry_point": f"{agents.__name__}.rsl_rl_ppo_cfg:HipExoPPORunnerCfg",
    },
)

gym.register(
    id="HipExo-Stairs-v0",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": f"{__name__}.env_cfg:HipExoStairsEnvCfg",
        "rsl_rl_cfg_entry_point": f"{agents.__name__}.rsl_rl_ppo_cfg:HipExoPPORunnerCfg",
    },
)
