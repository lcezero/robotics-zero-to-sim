"""02 参考解：1 自由度单摆 PD 控制 + 重力补偿（对齐 Modern Robotics Ch.11）。"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time
from pathlib import Path

if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("MUJOCO_GL"):
    _has_gpu = Path("/dev/nvidia0").exists() or Path("/dev/nvidiactl").exists()
    os.environ["MUJOCO_GL"] = "egl" if _has_gpu else "osmesa"

import matplotlib
matplotlib.use("Agg")  # 兼容无头服务器保存图片
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from PIL import Image

# 1 自由度单摆 MJCF：q=0 时自然竖直向下，q=+pi/2 (90°) 时水平向右
XML = """
<mujoco model="pendulum_pd">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <light pos="0 -2.5 2.5" dir="0 1 -0.6" diffuse="0.9 0.9 0.9"/>
    <camera name="front" pos="0.2 -2.2 1.0" xyaxes="1 0 0 0 0 1"/>
    <geom name="floor" type="plane" size="3 3 0.1" rgba="0.88 0.90 0.92 1"/>
    <!-- 支架底座 -->
    <geom name="stand" type="cylinder" fromto="0 0.12 0 0 0.12 1.0" size="0.04" rgba="0.35 0.38 0.42 1"/>
    <!-- 摆杆：围绕 y 轴旋转（正角度向 +x 抬起） -->
    <body name="pendulum" pos="0 0 1.0">
      <joint name="hinge" type="hinge" axis="0 -1 0" damping="0.08"/>
      <geom name="rod" type="capsule" fromto="0 0 0 0 0 -0.6" size="0.025" mass="0.2" rgba="0.2 0.55 0.85 1"/>
      <geom name="bob" type="sphere" pos="0 0 -0.6" size="0.075" mass="1.0" rgba="0.92 0.35 0.20 1"/>
    </body>
  </worldbody>
  <actuator>
    <!-- 直接力矩电机：data.ctrl[0] 就是施加在铰链上的力矩 (N·m) -->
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
    """单自由度 PD + 重力前馈控制公式。"""
    return kp * (q_target - q) - kd * dq + gravity_comp


def run_pendulum_pd(
    q_target: float = math.pi / 2,
    kp: float = 30.0,
    kd: float = 6.0,
    use_gravity_comp: bool = True,
    duration_sec: float = 4.0,
    capture_final_image: bool = False,
) -> dict[str, object]:
    """运行单摆控制仿真，返回时间序列与最终状态。"""
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    times: list[float] = []
    angles: list[float] = []
    velocities: list[float] = []
    torques: list[float] = []

    while data.time <= duration_sec:
        # 1. 读取当前关节角度 q (rad) 和角速度 dq (rad/s)
        q = float(data.qpos[0])
        dq = float(data.qvel[0])

        # 2. 读取 MuJoCo 自动算好的重力/科氏力偏置项 qfrc_bias
        grav = float(data.qfrc_bias[0]) if use_gravity_comp else 0.0

        # 3. 计算控制力矩并写入执行器 data.ctrl[0]
        tau = compute_pd_torque(q, dq, q_target, kp, kd, gravity_comp=grav)
        data.ctrl[0] = np.clip(tau, -50.0, 50.0)

        times.append(float(data.time))
        angles.append(q)
        velocities.append(dq)
        torques.append(float(data.ctrl[0]))

        # 4. 推进一步物理仿真
        mujoco.mj_step(model, data)

    final_rgb = None
    if capture_final_image:
        try:
            with mujoco.Renderer(model, height=360, width=480) as renderer:
                renderer.update_scene(data, camera="front")
                final_rgb = renderer.render().copy()
        except Exception as exc:
            print(f"[提示] 3D 终态截图暂不可用（{exc}），仍会正常输出三组对比曲线图。")

    return {
        "times": np.array(times),
        "angles": np.array(angles),
        "velocities": np.array(velocities),
        "torques": np.array(torques),
        "final_q": float(data.qpos[0]),
        "final_dq": float(data.qvel[0]),
        "final_rgb": final_rgb,
    }


def save_comparison_plot(out_path: Path) -> None:
    """运行 3 组对照实验，把曲线画在同一张图里方便肉眼对比。"""
    target = math.pi / 2  # 目标 90 度（水平位置，重力矩最大）
    res_p = run_pendulum_pd(q_target=target, kp=25.0, kd=0.0, use_gravity_comp=False)
    res_pd = run_pendulum_pd(q_target=target, kp=25.0, kd=6.0, use_gravity_comp=False)
    res_pdg = run_pendulum_pd(
        q_target=target, kp=25.0, kd=6.0, use_gravity_comp=True, capture_final_image=True
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8.5, 4.6), dpi=140)
    plt.axhline(math.degrees(target), color="black", linestyle="--", linewidth=1.2, label="Target (90 deg)")
    plt.plot(res_p["times"], np.degrees(res_p["angles"]), color="#d9534f", alpha=0.85, label="P only (kp=25, kd=0) -> oscillates")
    plt.plot(res_pd["times"], np.degrees(res_pd["angles"]), color="#f0ad4e", linewidth=2.0, label="PD only (kp=25, kd=6) -> sags under gravity")
    plt.plot(res_pdg["times"], np.degrees(res_pdg["angles"]), color="#2ca02c", linewidth=2.2, label="PD + Gravity Comp -> accurate 90 deg")
    plt.xlabel("Time (s)")
    plt.ylabel("Pendulum Angle (deg)")
    plt.title("1-DOF Pendulum: P vs PD vs PD + Gravity Compensation")
    plt.grid(True, alpha=0.3)
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

    if res_pdg["final_rgb"] is not None:
        img_path = out_path.parent / "02_pendulum_final.png"
        Image.fromarray(res_pdg["final_rgb"]).save(img_path)
        print(f"终态快照已保存: {img_path}")

    print(f"纯 PD 最终角度:         {math.degrees(res_pd['final_q']):6.2f}° (重力下垂误差 {math.degrees(target - res_pd['final_q']):+.2f}°)")
    print(f"PD + 重力补偿最终角度:  {math.degrees(res_pdg['final_q']):6.2f}° (误差 {math.degrees(target - res_pdg['final_q']):+.3f}°)")
    print(f"三组对照曲线已保存:     {out_path}")


def run_interactive_viewer() -> None:
    """在带图形桌面的环境实时观看 PD + 重力补偿把单摆稳稳抬起到 90°。"""
    import mujoco.viewer

    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    target = math.pi / 2
    print("已打开 3D 窗口：摆杆将自动抬起并停在水平 90°；你可以按住 Ctrl+右键 轻轻推它，观察控制器如何拉回来！")
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            step_start = time.time()
            with viewer.lock():
                q = float(data.qpos[0])
                dq = float(data.qvel[0])
                tau = compute_pd_torque(q, dq, target, kp=30.0, kd=6.0, gravity_comp=float(data.qfrc_bias[0]))
                data.ctrl[0] = np.clip(tau, -50.0, 50.0)
                mujoco.mj_step(model, data)
            viewer.sync()
            dt_left = model.opt.timestep - (time.time() - step_start)
            if dt_left > 0:
                time.sleep(dt_left)


def main() -> None:
    parser = argparse.ArgumentParser(description="02: 单摆 PD + 重力补偿实验")
    parser.add_argument("--viewer", action="store_true", help="打开 3D 交互窗口（macOS 请改用 mjpython）")
    args = parser.parse_args()

    if args.viewer:
        run_interactive_viewer()
        return

    out_path = Path(__file__).resolve().parent.parent / "outputs" / "02_pendulum_pd_compare.png"
    save_comparison_plot(out_path)


if __name__ == "__main__":
    main()
