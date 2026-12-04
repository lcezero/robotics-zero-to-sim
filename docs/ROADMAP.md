# 学习路线图与权威参考文档（Roadmap & Verified References）

本仓库所有实验均严格对标官方一手文档与经典机器人学教材，不跳步、不凭空造概念。

---

## 一、完整 4 阶段微阶梯（Stage 0 → Stage 4）

### Stage 0：环境热身（5 分钟）
- **`00_setup`**：验证 Python / NumPy / MuJoCo / 渲染后端（Ubuntu 4090 用 `MUJOCO_GL=egl`），确认绝不污染服务器原有的 Isaac Sim 5.0 / Isaac Lab 2.2.1 / ROS 2 Humble。

### Stage 1：MuJoCo 零基础起步（物理、控制、运动学）
- **`01_mj_falling_box`**：手写 20 行 MJCF XML，区分静态蓝图 `MjModel` 与动态状态 `MjData`，用 `mj_step` 推进物理并用 `mujoco.Renderer` 拍图。
  - 参考：[MuJoCo Python Bindings](https://mujoco.readthedocs.io/en/stable/python.html) | [Official `tutorial.ipynb`](https://github.com/google-deepmind/mujoco/blob/main/python/tutorial.ipynb)
- **`02_mj_pendulum_pd`**：1 自由度单摆，用 `data.ctrl` 施加力矩，亲手写 PD 控制器 $\tau = K_p(q_{\text{target}} - q) - K_d\dot{q}$，画曲线观察 $K_p$ 太大震荡、$K_d$ 太小过冲、加上重力补偿的效果。
  - 参考：*Modern Robotics* (Lynch & Park, [modernrobotics.org](http://modernrobotics.org)) Ch. 11（单自由度线性误差动力学与 PD 控制）
- **`03_mj_ur5e_joints`**：用 `scripts/fetch_assets.sh` 按需拉取 `universal_robots_ur5e/scene.xml`（固定基座 6 轴、无夹爪、自带 `home` keyframe 和 `attachment_site`），用位置控制让机械臂安全挥手。
  - 参考：[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) | [MIT 6.4210 *Robotic Manipulation*](https://manipulation.mit.edu/) Ch. 2（先用位置控制建立直觉）
- **`04_mj_ur5e_ik`**：调用 `mujoco.mj_jacSite` 获取末端雅可比矩阵，实现阻尼最小二乘（DLS）逆运动学，让 UR5e 末端在空间中平滑画圆。
  - 参考：*Modern Robotics* Ch. 5–6

### Stage 2（A 线）：ROS 2 Humble 工程通信与导航
- **`05_ros2_pubsub`**：用 `ros2 pkg create --build-type ament_python` 建独立功能包，手写 30 行 `rclpy` 发布者与订阅者，配合 `ros2 topic list/echo/hz` 和 `rqt_graph` 理解节点通信。
  - 参考：[ROS 2 Humble Official Tutorials](https://docs.ros.org/en/humble/Tutorials.html) | [鱼香 ROS《动手学 ROS2》](https://github.com/fishros/d2l-ros2)
- **`06_mujoco_ros2_bridge`**：用 `rclpy` + `mujoco` 写最小桥接节点，把 MuJoCo 的 `/joint_states` 发到 ROS 2，并订阅控制指令驱动仿真器。
- **`07_g2_nav2_client`**：不改 `/root/hello-robot` 源码，在独立 workspace 编写 Nav2 Action Client，理解 `map -> odom -> base_link` TF 树、代价地图（Costmap）与自主避障巡航。
  - 参考：[Nav2 Getting Started](https://docs.nav2.org/getting_started/index.html) | [Nav2 Concepts](https://docs.nav2.org/concepts/index.html)

### Stage 3（B 线）：Isaac Lab 2.2.1 GPU 并行 RL 与 MuJoCo Sim2Sim
- **`08_isaaclab_cartpole_tour`**：按 Isaac Lab 2.x 官方顺序跑通 `list_envs.py` → `zero_agent.py` → 精读 `Isaac-Cartpole-Direct-v0`（`isaaclab.envs.DirectRLEnv`）→ `rsl_rl/train.py` 训练 → `play.py` 导出 `policy.onnx`。
  - 参考：[Isaac Lab 2.x Documentation](https://isaac-sim.github.io/IsaacLab/)
- **`09_isaaclab_reward_ablation`**：复制极简配置，只改 1 个奖励权重（如动作平滑惩罚），对比 TensorBoard 曲线与仿真行为。
- **`10_isaac_to_mujoco_sim2sim`**：用 `onnxruntime` + `mujoco` 把 Isaac Lab 训好的策略迁移到 MuJoCo 跑起来，严格走完 5 项对齐自检。
  - 参考：[`unitreerobotics/unitree_rl_gym`](https://github.com/unitreerobotics/unitree_rl_gym) (`deploy_mujoco.py`) | Isaac Lab `sim2sim_transfer`

### Stage 4（C 线）：LeRobot 模仿学习与 $\pi_{0.5}$ / Motus 评测
- **`11_lerobot_eval_pusht`**：0 训练 2 分钟体验闭环评测：`lerobot-eval --policy.path=lerobot/diffusion_pusht --env.type=pusht --eval.n_episodes=10`。
  - 参考：[Hugging Face LeRobot Docs](https://huggingface.co/docs/lerobot) | [`gym-pusht`](https://github.com/huggingface/gym-pusht)
- **`12_lerobot_train_aloha`**：在 4090 上用 `lerobot-train` 先训 2D Push-T Diffusion Policy，再进 MuJoCo 双臂 `gym-aloha` 训 ACT，亲手验证 `policy.reset()` 与 `make_pre_post_processors` 归一化。
  - 参考：[`gym-aloha`](https://github.com/huggingface/gym-aloha) | [SmolVLA Docs](https://huggingface.co/docs/lerobot/en/policies/smolvla)
- **`13_g2_vla_worldmodel_eval`**：封装轻量评测脚手架，对服务器预装的 $\pi_{0.5}$ / Motus 做 10 组可控扰动测试，输出成功率与失败归因表。
  - 参考：[Physical Intelligence `openpi`](https://github.com/Physical-Intelligence/openpi) | [LeRobot $\pi_{0.5}$ Guide](https://huggingface.co/docs/lerobot/en/policies/pi05)

---

## 二、新手高频避坑清单（全部来自官方文档）

1. **MuJoCo 渲染后端**：
   - macOS 开交互窗口必须用 **`mjpython script.py`**，直接 `python` 调 `launch_passive` 会崩溃。
   - Ubuntu 无头服务器必须在 **`import mujoco` 之前**设置 `MUJOCO_GL=egl`（4090 硬件渲染）。
2. **Isaac Lab → MuJoCo Sim2Sim 5 大对齐检查**：
   - 关节索引顺序映射（USD 树顺序 vs MJCF XML 顺序）
   - 动作语义 $q_{\text{target}} = \text{action} \times \text{action\_scale} + q_{\text{default}}$ 与 PD 增益一致
   - 控制频率对齐：$\text{policy\_dt} = \text{sim\_dt} \times \text{decimation}$
   - 观测向量拼接顺序、缩放系数与历史帧一致
   - 四元数约定为 `[w, x, y, z]` 与重力投影方向一致
3. **LeRobot 模仿学习 / VLA 4 大常见 Bug**：
   - 每个 episode 结束必须调用 **`policy.reset()`**，否则 action chunking 会残留上一局的动作导致开局猛抽。
   - 图像与动作必须走 **`make_pre_post_processors`** 按 `stats.json` 做归一化/反归一化。
   - 控制频率与 action chunk 步长要对齐。
   - 相机字典 key（如 `observation.images.top`）与分辨率需与 `info.json` 严格一致。
