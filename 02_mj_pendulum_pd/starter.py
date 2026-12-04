"""02 动手练习：补全下面 4 处 TODO，然后运行 `python 02_mj_pendulum_pd/check.py` 验收。"""

from __future__ import annotations

import math
import os
import sys

from pathlib import Path

if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("MUJOCO_GL"):
    _has_gpu = Path("/dev/nvidia0").exists() or Path("/dev/nvidiactl").exists()
    os.environ["MUJOCO_GL"] = "egl" if _has_gpu else "osmesa"

import mujoco
import numpy as np

XML = """
<mujoco model="pendulum_pd">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <light pos="0 -2.5 2.5" dir="0 1 -0.6" diffuse="0.9 0.9 0.9"/>
    <camera name="front" pos="0.2 -2.2 1.0" xyaxes="1 0 0 0 0 1"/>
    <geom name="floor" type="plane" size="3 3 0.1" rgba="0.88 0.90 0.92 1"/>
    <geom name="stand" type="cylinder" fromto="0 0.12 0 0 0.12 1.0" size="0.04" rgba="0.35 0.38 0.42 1"/>
    <body name="pendulum" pos="0 0 1.0">
      <joint name="hinge" type="hinge" axis="0 -1 0" damping="0.08"/>
      <geom name="rod" type="capsule" fromto="0 0 0 0 0 -0.6" size="0.025" mass="0.2" rgba="0.2 0.55 0.85 1"/>
      <geom name="bob" type="sphere" pos="0 0 -0.6" size="0.075" mass="1.0" rgba="0.92 0.35 0.20 1"/>
    </body>
  </worldbody>
  <actuator>
    <motor name="hinge_motor" joint="hinge" gear="1" ctrlrange="-50 50"/>
  </actuator>
</mujoco>
"""


def compute_pd_torque(
    q: float,
    dq: float,
    q_target: float,
    kp: float,
    kd: float,
    gravity_comp: float = 0.0,
) -> float:
    """计算 PD + 重力前馈力矩。"""
    # TODO 1: 按公式返回 kp * (q_target - q) - kd * dq + gravity_comp
    raise NotImplementedError("请完成 TODO 1：实现 compute_pd_torque 公式")


def run_pendulum_pd(
    q_target: float = math.pi / 2,
    kp: float = 30.0,
    kd: float = 6.0,
    use_gravity_comp: bool = True,
    duration_sec: float = 4.0,
) -> dict[str, object]:
    """运行单摆控制仿真，返回时间序列与最终状态。"""
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    times: list[float] = []
    angles: list[float] = []

    while data.time <= duration_sec:
        # TODO 2: 从 data 读取当前单摆的关节角度 q 和角速度 dq（提示：都是索引 0）
        q = 0.0
        dq = 0.0

        # TODO 3: 当 use_gravity_comp 为 True 时，读取重力补偿项 float(data.qfrc_bias[0])，否则为 0.0
        grav = 0.0

        tau = compute_pd_torque(q, dq, q_target, kp, kd, gravity_comp=grav)

        # TODO 4: 把力矩写入 data.ctrl[0]（可用 np.clip(tau, -50.0, 50.0) 限幅），再调用 mujoco.mj_step(model, data)
        raise NotImplementedError("请完成 TODO 4：写入 data.ctrl[0] 并推进 mj_step")

        times.append(float(data.time))
        angles.append(q)

    return {
        "times": np.array(times),
        "angles": np.array(angles),
        "final_q": float(data.qpos[0]),
        "final_dq": float(data.qvel[0]),
    }


def main() -> None:
    res = run_pendulum_pd()
    print(f"最终角度: {math.degrees(res['final_q']):.2f}° (目标 90.00°), 最终角速度: {res['final_dq']:.4f} rad/s")


if __name__ == "__main__":
    main()
