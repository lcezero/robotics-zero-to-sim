"""01 动手练习：补全下面 4 处 TODO，然后运行 `python 01_mj_falling_box/check.py` 验收。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("MUJOCO_GL"):
    _has_gpu = Path("/dev/nvidia0").exists() or Path("/dev/nvidiactl").exists()
    os.environ["MUJOCO_GL"] = "egl" if _has_gpu else "osmesa"

import mujoco
import numpy as np
from PIL import Image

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


def _try_create_renderer(model: mujoco.MjModel) -> mujoco.Renderer | None:
    try:
        return mujoco.Renderer(model, height=320, width=400)
    except Exception:
        return None


def run_falling_box(duration_sec: float = 1.5) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """运行方块自由落体仿真，返回 (时间数组, 高度数组, 3 帧关键画面或空列表)。"""
    # TODO 1: 用 mujoco.MjModel.from_xml_string(XML) 加载模型蓝图
    model = None

    # TODO 2: 用 mujoco.MjData(model) 创建动态仿真数据
    data = None

    if model is None or data is None:
        raise NotImplementedError("请先完成 TODO 1 和 TODO 2：创建 model 与 data")

    mujoco.mj_forward(model, data)

    times: list[float] = []
    z_heights: list[float] = []
    frames: list[np.ndarray] = []
    capture_times = [0.0, 0.35, duration_sec - 0.01]
    next_capture_idx = 0

    renderer = _try_create_renderer(model)
    try:
        while data.time <= duration_sec:
            times.append(float(data.time))

            # TODO 3: 从 data.qpos 读取方块当前的 z 轴高度（提示：freejoint 顺序是 x, y, z, ...）
            z = 0.0
            z_heights.append(z)

            if renderer is not None and next_capture_idx < len(capture_times) and data.time >= capture_times[next_capture_idx]:
                renderer.update_scene(data, camera="overview")
                frames.append(renderer.render().copy())
                next_capture_idx += 1

            # TODO 4: 调用 mujoco.mj_step(model, data) 让物理世界往前走一步
            # （注意：如果忘了调用 mj_step，data.time 不会增加，循环会一直卡住！）
            raise NotImplementedError("请完成 TODO 4：调用 mujoco.mj_step(model, data)")
    finally:
        if renderer is not None:
            renderer.close()

    return np.array(times), np.array(z_heights), frames


def main() -> None:
    times, z_heights, frames = run_falling_box()
    print(f"运行完成！初始高度 {z_heights[0]:.3f}m -> 最终高度 {z_heights[-1]:.3f}m")
    if frames:
        out_path = Path(__file__).resolve().parent.parent / "outputs" / "01_starter_frames.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.concatenate(frames, axis=1)).save(out_path)
        print(f"三格连环画已保存至 {out_path}")


if __name__ == "__main__":
    main()
