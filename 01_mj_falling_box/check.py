"""01 自动验收脚本：检查你的 starter.py（或参考解 solution.py）是否全部通过。"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np


def load_module(script_path: Path):
    spec = importlib.util.spec_from_file_location("lab01_mod", script_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description="验收 01_mj_falling_box")
    parser.add_argument("--target", choices=["starter", "solution"], default="starter")
    args = parser.parse_args()

    script_path = Path(__file__).resolve().parent / f"{args.target}.py"
    print(f"=== 正在验收: {script_path.name} ===")

    try:
        mod = load_module(script_path)
        times, z_heights, frames = mod.run_falling_box(duration_sec=1.5)
    except NotImplementedError as exc:
        print(f"[待完成] {exc}")
        return 1
    except Exception as exc:
        print(f"[FAIL] 运行出错: {exc}")
        return 1

    checks_ok = True

    if len(times) < 500 or float(times[-1]) < 1.45:
        print(f"[FAIL] 仿真步数或时长异常: steps={len(times)}, last_time={times[-1] if len(times) else 0}")
        checks_ok = False
    else:
        print(f"[OK] 物理步进正常: 共 {len(times)} 步, 时长 {times[-1]:.2f}s")

    if not (1.45 <= float(z_heights[0]) <= 1.55):
        print(f"[FAIL] 初始高度应接近 1.50m，实际读到 {z_heights[0]:.3f}m（检查 TODO 3 是否读了 data.qpos[2]）")
        checks_ok = False
    else:
        print(f"[OK] 初始高度正确: {z_heights[0]:.3f} m")

    if not (0.08 <= float(z_heights[-1]) <= 0.13):
        print(f"[FAIL] 落地后高度应稳定在 0.10m 附近（方块半高），实际为 {z_heights[-1]:.3f}m")
        checks_ok = False
    else:
        print(f"[OK] 方块已平稳落到地面: 最终高度 {z_heights[-1]:.3f} m")

    if len(frames) == 0:
        print("[提示] 当前环境未启用 3D 离屏渲染（无卡模式正常现象），跳过图像像素校验")
    elif len(frames) != 3 or any(f.shape != (320, 400, 3) or f.dtype != np.uint8 for f in frames):
        print(f"[FAIL] 渲染画面数量或尺寸异常: count={len(frames)}")
        checks_ok = False
    elif float(np.abs(frames[0].astype(float) - frames[-1].astype(float)).mean()) < 0.5:
        print("[FAIL] 第 1 帧和最后 1 帧几乎一模一样，说明方块在画面里没动")
        checks_ok = False
    else:
        print("[OK] 离屏渲染 3 帧画面全部正常，且方块明显下落")

    if checks_ok:
        print("\n[PASS] 01_mj_falling_box 全部验收通过！可以继续进入 02_mj_pendulum_pd。")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
