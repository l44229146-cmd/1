# Git 同步流程（本地 → GitHub → 云端）

> ⚠️ 未在云端验证；脚本仅做过语法检查。仓库：`l44229146-cmd/1`。

## 原则

- **代码、配置、文档入 Git；模型权重、日志、训练结果、视频不入 Git**（见根目录 `.gitignore`）。
- **绝不把密钥/令牌写进仓库、脚本或命令历史。** 私钥只存在云端 `~/.ssh`，随实例销毁。
- 云端只推送到专用分支 `cloud/日期`，由你在本地审核后合并，不直接改 `main`。

## 1. 本地 → GitHub

```powershell
git add -A; git commit -m "说明"; git push
```
推送前确认 `git status` 里没有大文件/密钥（`.gitignore` 对已入库文件不生效，如 `walking_sim/models/*.zip` 已在历史中，约 7MB×4，保持现状即可，不要新增）。

## 2. 云端首次 clone（Deploy key 方案，推荐）

1. 公开仓库可直接 `git clone https://github.com/l44229146-cmd/1.git`；私有仓库首次 clone 需认证，先用下方方案 B，或把仓库临时设为公开（不推荐）。
2. clone 后运行 `bash cloud-prep/scripts/git_cloud_setup.sh "名字" "邮箱"`：生成云端专用 ed25519 密钥，并**只打印公钥**。到 GitHub 仓库 `Settings → Deploy keys → Add deploy key` 粘贴，勾选 *Allow write access*（需要回推时）。
3. `ssh -T git@github.com` 测试；首次连接核对 GitHub 官方公布的主机指纹再输入 yes。
4. 把 remote 改为 SSH：`git remote set-url origin git@github.com:l44229146-cmd/1.git`。
5. 租期结束：在 GitHub 删除该 Deploy key。

**方案 B（私有仓库首次 clone / 不想用 SSH）**：使用 GitHub CLI 交互登录 `gh auth login`（浏览器设备码），或 fine-grained PAT（仅此仓库、仅 Contents 读写、短有效期），**在提示符里手动输入，不要写进命令行参数、脚本或 `~/.bashrc`**。用完 `gh auth logout` 并在 GitHub 撤销令牌。

## 3. 云端改动 → 回推

```bash
bash cloud-prep/scripts/git_cloud_push.sh "云端：调整奖励权重"
```
脚本会：新建/重置 `cloud/日期` 分支 → `git add -A` → 拒绝 >5MB 文件与疑似密钥 → 提交 → 推送。
本地合并：`git fetch; git merge origin/cloud/日期`（或开 PR 审核）。

## 4. 大文件与结果备份

| 内容 | 位置 | 备份方式 |
|---|---|---|
| 权重 / 日志 / 视频 | 云端 `/root/autodl-tmp`（数据盘） | `backup_results.sh` 打包 → `scp`/`rsync`/网盘下载 |
| 需长期保存的最终模型 | 本地磁盘 + 网盘 | 不进 Git；如需版本管理考虑 Git LFS 或 GitHub Release（**待确认**，注意额度与许可） |

下载示例（主机、端口取自 AutoDL 控制台，此处为占位符）：
```bash
scp -P <端口> root@<主机>:/root/autodl-tmp/backups/results_<时间>.tar.gz .
rsync -avP -e "ssh -p <端口>" root@<主机>:/root/autodl-tmp/backups/ ./backups/
```

## 5. 防 15 天释放提醒

- 每次关机前跑 `backup_results.sh` 并**确认本地收到**。
- 在本地日历设提醒：关机日 + 10 天（“要么开机一次/续期，要么确认备份已下载”）；释放规则以平台当前说明为准（来自你给的背景，待确认官方页面）。
- 代码已在 GitHub，释放实例只会丢失环境与未备份的训练产物；环境可由 `install_isaac.sh` 重建。
