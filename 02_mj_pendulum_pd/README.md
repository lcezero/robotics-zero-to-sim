# 02：1 自由度单摆与 PD 控制——亲手感受机器人控制的灵魂

> **预计耗时**：30–40 分钟
> **本节只学 1 件事**：用单关节铰链（`<hinge>`）+ 电机（`<motor>`）+ 1 行 PD 公式，把一根自然下垂的摆杆稳稳抬起并停在水平 90°。
> **权威参考**：
> - *Modern Robotics* (Lynch & Park, [modernrobotics.org](http://modernrobotics.org)) Ch. 11（从单自由度关节开始讲 PID 与重力前馈）
> - [MuJoCo Python Bindings 官方文档](https://mujoco.readthedocs.io/en/stable/python.html)（`data.ctrl` 与 `data.qfrc_bias`）

---

## 一、大白话理解 PD 控制 + 重力补偿

在 6 轴机械臂和四足机器人里，底层最常用的控制器本质上就这一行公式：

$$\tau = K_p (q_{\text{target}} - q) - K_d \dot{q} + \tau_{\text{gravity}}$$

把它拆成 3 个日常直觉就能秒懂：
1. **弹簧项 $K_p(q_{\text{target}} - q)$**：离目标角度越远，拉力越大；**但光靠弹簧会来回狂晃停不下来**（欠阻尼震荡）。
2. **阻尼器项 $-K_d\dot{q}$**：摆杆转得越快，刹车力越大，用来**消除晃荡、让动作丝滑停稳**。
3. **重力补偿项 $\tau_{\text{gravity}}$（MuJoCo 里直接读 `data.qfrc_bias[0]`）**：
   - 把摆杆举到水平 90° 时，重力一直在往下拽；如果只靠纯 PD，摆杆会略微往下**垂一点点（稳态误差）**才能产生抵消重力的弹簧力。
   - 加上 `data.qfrc_bias[0]` 后，电机先提前顶住重力，摆杆就能**零误差精准停在 90°**！

---

## 二、按 4 步动手做

```bash
# 第 1 步：运行参考答案，自动对比 3 组控制器并画图
python 02_mj_pendulum_pd/solution.py
# 打开 outputs/02_pendulum_pd_compare.png，一眼看懂：
#   红线（纯 P, kd=0）：疯狂来回晃荡
#   橙线（纯 PD, 无重力补偿）：能停稳，但明显垂在 90° 下方
#   绿线（PD + 重力补偿）：丝滑精准停在 90° 虚线上！

# （可选）在图形桌面看实时 3D 单摆抬起过程：
python 02_mj_pendulum_pd/solution.py --viewer
# （macOS 本机请改用 mjpython 02_mj_pendulum_pd/solution.py --viewer）

# 第 2 步：打开 02_mj_pendulum_pd/starter.py，完成里面的 4 处 TODO

# 第 3 步：一键验收你的控制器
python 02_mj_pendulum_pd/check.py
```

---

## 三、推荐顺手玩的 2 分钟小实验

打开 `solution.py` 改一下参数再跑，直接看 `outputs/02_pendulum_pd_compare.png` 的变化：
- 把 `kp` 调大到 `120`、`kd` 保持 `1.0`：感受高频抖动（机械臂“抽筋”的原因）。
- 把 `kd` 调大到 `25.0`：感受“像泡在蜂蜜里一样”慢吞吞爬到目标（过阻尼）。
