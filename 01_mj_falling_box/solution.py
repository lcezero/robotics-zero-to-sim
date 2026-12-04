"""01 参考解：20 行 XML + MjModel / MjData / mj_step + 离屏渲染。"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# 在无头 Linux 服务器上，必须在 import mujoco 前设置 EGL 后端
if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("MUJOCO_GL"):
    os.environ["MUJOCO_GL"] = "egl"

import mujoco
import numpy as np
from PIL import Image

# 最小 MJCF 场景：一块棋盘格地板 + 一个初始悬空在 z=1.5m 的红色方块
XML = """
<mujoco model="falling_box">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <asset>
    <texture name="grid" type="2d" builtin="checker" width="512" height="512"
             rgb1="0.88 0.90 0.92" rgb2="0.72 0.76 0.80"/>
    <material name="grid_mat" texture="grid" texrepeat="6 6" reflectance="0.1"/>
  </asset>
  <worldbody>
    <light pos="1.5 -1.5 3.0" dir="-0.4 0.4 -1" diffuse="0.9 0.9 0.9"/>
    <camera name="overview" pos="2.8 -2.8 1.45" xyaxes="0.707 0.707 0 -0.13 0.13 0.983"/>
    <geom name="floor" type="plane" size="4 4 0.1" material="grid_mat"/>
    <body name="red_box" pos="0 0 1.5">
      <freejoint/>
      <geom name="box_geom" type="box" size="0.1 0.1 0.1" rgba="0.88 0.25 0.22 1"/>
    </body>
  </worldbody>
</mujoco>
"""


def run_falling_box(duration_sec: float = 1.5) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """运行方块自由落体仿真，返回 (时间数组, 高度数组, 3 帧关键画面)。"""
    # 1. 编译静态蓝图 (MjModel) 并创建动态状态账本 (MjData)
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)

    # 先算一次初始运动学，确保相机渲染第 0 帧时位置准确
    mujoco.mj_forward(model, data)

    times: list[float] = []
    z_heights: list[float] = []
    frames: list[np.ndarray] = []
    capture_times = [0.0, 0.35, duration_sec - 0.01]
    next_capture_idx = 0

    with mujoco.Renderer(model, height=320, width=400) as renderer:
        while data.time <= duration_sec:
            # 2. 记录当前时间与方块高度 (freejoint 的 qpos 顺序是 x, y, z, qw, qx, qy, qz)
            times.append(float(data.time))
            z_heights.append(float(data.qpos[2]))

            # 在 3 个关键时刻拍下 RGB 照片
            if next_capture_idx < len(capture_times) and data.time >= capture_times[next_capture_idx]:
                renderer.update_scene(data, camera="overview")
                frames.append(renderer.render().copy())
                next_capture_idx += 1

            # 3. 推进一个物理步长 (默认 0.002 秒)
            mujoco.mj_step(model, data)

    return np.array(times), np.array(z_heights), frames


def save_storyboard(frames: list[np.ndarray], out_path: Path) -> None:
    """把 3 帧关键画面横向拼成一张连环画保存。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    strip = np.concatenate(frames, axis=1)
    Image.fromarray(strip).save(out_path)


def run_interactive_viewer() -> None:
    """在带图形桌面的环境打开实时 3D 交互窗口。"""
    import mujoco.viewer

    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    print("已打开 3D 窗口：可按住左键旋转视角、按 Backspace 重置方块位置，关闭窗口退出。")
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            step_start = time.time()
            with viewer.lock():
                mujoco.mj_step(model, data)
            viewer.sync()
            dt_left = model.opt.timestep - (time.time() - step_start)
            if dt_left > 0:
                time.sleep(dt_left)


def main() -> None:
    parser = argparse.ArgumentParser(description="01: MuJoCo 自由落体方块示例")
    parser.add_argument("--viewer", action="store_true", help="打开 3D 交互窗口（macOS 请改用 mjpython）")
    args = parser.parse_args()

    if args.viewer:
        run_interactive_viewer()
        return

    times, z_heights, frames = run_falling_box()
    out_path = Path(__file__).resolve().parent.parent / "outputs" / "01_falling_box_frames.png"
    save_storyboard(frames, out_path)
    print(f"仿真步数: {len(times)} 步 (总时长 {times[-1]:.2f}s)")
    print(f"初始高度: {z_heights[0]:.3f} m -> 落地高度: {z_heights[-1]:.3f} m（方块半高 0.100 m）")
    print(f"三格连环画已保存: {out_path}")


if __name__ == "__main__":
    main()
