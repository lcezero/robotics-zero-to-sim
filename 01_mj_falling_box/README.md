# 01：掉落的方块——认识 MuJoCo 的 4 个核心积木

> **预计耗时**：20–30 分钟
> **本节只学 1 件事**：用 20 行 MJCF XML 搭一个最小物理世界，搞懂 `MjModel`、`MjData`、`mj_step` 和 `mujoco.Renderer` 分别干什么。
> **权威参考**：
> - [MuJoCo Official Tutorial (`tutorial.ipynb`)](https://github.com/google-deepmind/mujoco/blob/main/python/tutorial.ipynb)
> - [MuJoCo Python Bindings 官方文档](https://mujoco.readthedocs.io/en/stable/python.html)

---

## 一、大白话理解 4 个核心概念

1. **MJCF（XML 场景描述）**：告诉 MuJoCo 场景里有什么（地面、方块、灯光、相机）。
   - 注意一个关键规则：**`<body>` 默认被钉死在空中（0 自由度）**，只有加上 `<freejoint/>`（或铰链关节 `<joint>`），物体才会在重力下自由运动。
2. **`MjModel`（静态蓝图）**：把 XML 编译出来的只读设计图——包含物体质量、大小、重力等固定参数。
3. **`MjData`（动态账本）**：每一毫秒都在变化的实时状态——例如方块此刻的位置 `data.qpos`、速度 `data.qvel`、当前仿真时间 `data.time`。
   - 对 `<freejoint/>` 物体，`data.qpos` 有 **7 个数**：前 3 个是位置 `(x, y, z)`，后 4 个是四元数姿态 `(w, x, y, z)`。所以方块高度就是 **`data.qpos[2]`**。
4. **`mujoco.mj_step(model, data)`（往前走 1 步）**：按物理定律推进一小步时间（默认 0.002 秒），把结果写回 `data`。

---

## 二、按 4 步动手做

```bash
# 第 1 步：先运行参考答案，亲眼看看效果（会生成三格连环画）
python 01_mj_falling_box/solution.py
# 生成图片位置: outputs/01_falling_box_frames.png

# （可选）如果服务器有图形桌面想看实时 3D 窗口：
python 01_mj_falling_box/solution.py --viewer
# （如果你在 macOS 本地运行 3D 窗口，需改用 mjpython）
# mjpython 01_mj_falling_box/solution.py --viewer

# 第 2 步：打开 01_mj_falling_box/starter.py，完成里面的 4 处 TODO

# 第 3 步：一键验收你的代码
python 01_mj_falling_box/check.py
```

---

## 三、思考一个小问题（做完后顺手试试）

试着把 `starter.py` 的 XML 里 `<freejoint/>` 删掉再跑一次，看看方块的高度 `z` 还会不会掉下来？你会立刻记住 MuJoCo“默认物体 0 自由度”的底层规则。
