# cloud-prep：首次租用云 GPU 前的准备

> ⚠️ **未在 GPU 上验证**。本机无 RTX 显卡；这里只做过 `bash -n`、`shellcheck`、`python -m compileall` 检查。

| 内容 | 位置 |
|---|---|
| 上线清单（先读） | `docs/01_云端上线清单.md` |
| Git 同步与备份 | `docs/02_Git同步流程.md` |
| 待确认事项 | `docs/03_待确认事项.md` |
| 云端脚本 | `scripts/`：`check_env.sh`、`install_isaac.sh`、`verify_minimal.sh`、`backup_results.sh`、`git_cloud_setup.sh`、`git_cloud_push.sh` |
| 任务骨架（Isaac Lab 外部扩展） | `hip_exo_ext/`：`HipExo-Flat-v0`、`HipExo-Stairs-v0`；设备参数在 `exo_params.py`（全是 TODO） |

骨架要点：基于官方 H1 locomotion（占位人体，非人体模型）；观测 `policy` 仅含真实可得传感器（骨盆 IMU、髋编码器、上一步动作），`critic` 含仿真特权量；连续个体参数采样接口；外骨骼力矩动作接口（需填写力矩上限后才能创建环境）；奖励/终止为占位。
与 `walking_sim/`（MyoSuite/Gymnasium 本地基线）互相独立。
