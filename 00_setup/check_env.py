"""Stage 0 环境自检脚本：验证 Python / NumPy / MuJoCo / 渲染（兼容有卡 4090 与无卡 CPU 模式）。"""

from __future__ import annotations

import os
import platform
import sys
from pathlib import Path


def _auto_configure_mujoco_gl() -> bool:
    """在无图形桌面的 Linux 服务器上，按是否有 NVIDIA GPU 自动选择 egl 或 osmesa。"""
    has_nvidia_gpu = Path("/dev/nvidia0").exists() or Path("/dev/nvidiactl").exists()
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("MUJOCO_GL"):
        os.environ["MUJOCO_GL"] = "egl" if has_nvidia_gpu else "osmesa"
    return has_nvidia_gpu


HAS_GPU = _auto_configure_mujoco_gl()


def main() -> int:
    print("=== Stage 0: 环境自检开始 ===")
    print(f"OS       : {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python   : {sys.version.split()[0]} ({sys.executable})")
    print(f"GPU 设备 : {'检测到 NVIDIA GPU' if HAS_GPU else '无卡模式 (仅 CPU)'}")
    print(f"MUJOCO_GL: {os.environ.get('MUJOCO_GL', '(default)')}")

    try:
        import matplotlib
        import mujoco
        import numpy as np
        from PIL import Image
    except ImportError as exc:
        print(f"\n[FAIL] 缺少依赖包: {exc}")
        print("请先在仓库根目录运行: bash scripts/setup_server_env.sh")
        print("并激活虚拟环境:       source .venv_mujoco/bin/activate")
        return 1

    print(f"MuJoCo   : {mujoco.__version__}")
    print(f"NumPy    : {np.__version__}")
    print(f"Matplotlib: {matplotlib.__version__}")

    # 1. 最小物理步进测试（纯 CPU 即可跑通）
    xml = """
    <mujoco model="env_check">
      <worldbody>
        <light pos="0 0 3" dir="0 0 -1"/>
        <geom name="floor" type="plane" size="2 2 0.1" rgba="0.85 0.85 0.85 1"/>
        <body name="ball" pos="0 0 0.8">
          <freejoint/>
          <geom type="sphere" size="0.15" rgba="0.2 0.55 0.9 1"/>
        </body>
      </worldbody>
    </mujoco>
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    z_start = float(data.qpos[2])
    for _ in range(50):
        mujoco.mj_step(model, data)
    z_end = float(data.qpos[2])
    assert z_end < z_start, f"物理步进异常: z_start={z_start}, z_end={z_end}"
    print(f"[OK] 物理引擎正常: 小球高度从 {z_start:.3f}m 下落到 {z_end:.3f}m")

    # 2. 离屏渲染测试（无卡模式若系统未装 libosmesa6，则温和提示并允许继续做纯物理+曲线实验）
    try:
        with mujoco.Renderer(model, height=240, width=320) as renderer:
            renderer.update_scene(data)
            rgb = renderer.render()
        assert rgb.shape == (240, 320, 3) and rgb.dtype == np.uint8
        assert float(rgb.std()) > 1.0, "渲染图像内容异常（疑似纯黑/纯白）"

        repo_root = Path(__file__).resolve().parent.parent
        out_dir = repo_root / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "00_env_check.png"
        Image.fromarray(rgb).save(out_path)
        print(f"[OK] 离屏渲染正常: 已保存测试图 -> {out_path}")
    except Exception as exc:
        if not HAS_GPU and sys.platform.startswith("linux"):
            print(f"[提示] 当前为无卡模式，3D 离屏渲染不可用（{exc}）。")
            print("       不影响学习 01/02 的物理仿真与曲线绘制！如需无卡 3D 渲染可安装: apt-get install -y libosmesa6")
        else:
            print(f"\n[FAIL] 离屏渲染失败: {exc}")
            print("可尝试设置 MUJOCO_GL=egl 或 MUJOCO_GL=osmesa 后重试。")
            return 1

    print("\n[PASS] Stage 0 环境全部通过！可以进入 01_mj_falling_box 开始第一个微实验。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
