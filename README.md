# Robotics Zero-to-Sim：新手友好的机器人仿真微实验库

> 从零起步，用 **每节 30–60 分钟、50–100 行核心代码** 的小实验，循序渐进打通 **MuJoCo → ROS 2 Humble → Isaac Lab 2.2.1（RL + Sim2Sim）→ LeRobot / VLA**。
>
> 面向 **Ubuntu 22.04 + RTX 4090** 远程服务器（兼容无头终端与桌面 GUI），仓库本身只放纯文本代码和讲义（< 2 MB），不占本地空间，也不污染服务器原有的 Isaac / ROS 2 环境。

---

## 一、在远程 Ubuntu 服务器上 3 分钟起步

打开服务器终端，依次执行下面 4 行命令：

```bash
# 1. 下载本仓库（体积 < 1 MB；国内算力自由服务器推荐加 gh-proxy.org 加速）
git clone https://gh-proxy.org/https://github.com/lcezero/robotics-zero-to-sim.git
cd robotics-zero-to-sim

# 2. 创建独立隔离的 MuJoCo 虚拟环境（不会碰系统的 Isaac Lab / ROS 2）
bash scripts/setup_server_env.sh

# 3. 激活虚拟环境
source .venv_mujoco/bin/activate
```

> **提示**：以后每次重开终端，只需要进目录执行 `source .venv_mujoco/bin/activate` 即可。
> 脚本会自动适配**有卡 4090（`egl`）**和**无卡 CPU 模式（`osmesa` / 自动降级画曲线）**，两种模式都能直接跑通！

---

## 二、每节固定的“新手 4 步学法”

不要一上来就对着空白文件硬写！每一节微实验里都有统一的 4 个文件，按顺序走就不会卡壳：

1. **看 `README.md`**（3 分钟）：只学本节 **1 个核心概念**，附大牛教材/官方文档原链接。
2. **跑 `solution.py`**（2 分钟）：先亲眼看到程序跑起来是什么效果（会生成图或打开窗口），建立直觉。
3. **写 `starter.py`**（15–30 分钟）：文件里只挖空了 **3–5 处最关键的 `TODO`**，对照注释和刚才看懂的逻辑自己补全。
4. **跑 `check.py`**（1 分钟）：一键自动批改你写的 `starter.py`，哪一步错了会直接告诉你原因和提示。

```bash
# 以第 1 节为例：
python 01_mj_falling_box/solution.py   # 先看标准效果
# 编辑 01_mj_falling_box/starter.py 完成 TODO 后：
python 01_mj_falling_box/check.py      # 自动检查你的代码
```

---

## 三、当前进度与微阶梯总览

详细大纲、权威教材出处与避坑清单见 [docs/ROADMAP.md](docs/ROADMAP.md)。

| 阶段 | 目录 | 核心概念（每节只学 1 件事） | 对标官方文档 / 教材 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 0** | `00_setup/` | 环境自检、离屏渲染出图、Git 基础操作 | MuJoCo Python Docs | **已交付 (v0)** |
| **Stage 1** | `01_mj_falling_box/` | 20 行 MJCF XML、`MjModel`/`MjData`、`mj_step`、相机渲染 | MuJoCo 官方 `tutorial.ipynb` | **已交付 (v0)** |
| **Stage 1** | `02_mj_pendulum_pd/` | 1 自由度单摆与 PD 控制器（调 $K_p, K_d$ 直观感受震荡与稳定） | *Modern Robotics* Ch.11 | **已交付 (v0)** |
| **Stage 1** | `03_mj_ur5e_joints/` | 按需拉取 `ur5e` 机械臂，读关节/末端位置并用位置执行器挥手 | `mujoco_menagerie` + MIT 6.4210 | 待解锁 |
| **Stage 1** | `04_mj_ur5e_ik/` | 用 `mj_jacSite` 写极简阻尼最小二乘（DLS）IK，末端空中画圆 | *Modern Robotics* Ch.5–6 | 待解锁 |
| **Stage 2 (A)** | `05_ros2_pubsub/` ~ `07_g2_nav2_client/` | ROS 2 `rclpy` 最简收发 → MuJoCo↔ROS 2 桥接 → G2 Nav2 自主巡航 | ROS 2 Humble / 鱼香 ROS / Nav2 | 规划中 |
| **Stage 3 (B)** | `08_isaaclab_cartpole_tour/` ~ `10_isaac_to_mujoco_sim2sim/` | Isaac Lab 2.2.1 `zero_agent` & CartPole → 奖励消融 → ONNX Sim2Sim | Isaac Lab 2.2.x / `unitree_rl_gym` | 规划中 |
| **Stage 4 (C)** | `11_lerobot_eval_pusht/` ~ `13_g2_vla_worldmodel_eval/` | LeRobot 零训练评测 Push-T → 4090 训 ALOHA ACT → 评测 $\pi_{0.5}$ / Motus | Hugging Face LeRobot / OpenPi | 规划中 |

---

## 四、常用命令速查（忘记 Git / Linux 命令时看这里）

```bash
# 拉取仓库最新更新（以后我推送了下一批实验后执行）
git pull

# 只拉取某一个 MuJoCo 官方机器人模型（例如 UR5e，约 10 MB，Stage 1.3 用到）
bash scripts/fetch_assets.sh universal_robots_ur5e

# 如果你在 macOS 本机运行带交互窗口的脚本，请把 python 换成 mjpython：
mjpython 02_mj_pendulum_pd/solution.py --viewer
```
