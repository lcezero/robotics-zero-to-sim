"""02 自动验收脚本：单元测试 PD 公式 + 仿真验证单摆收敛与重力补偿效果。"""

from __future__ import annotations

import argparse
import importlib.util
import math
from pathlib import Path


def load_module(script_path: Path):
    spec = importlib.util.spec_from_file_location("lab02_mod", script_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description="验收 02_mj_pendulum_pd")
    parser.add_argument("--target", choices=["starter", "solution"], default="starter")
    args = parser.parse_args()

    script_path = Path(__file__).resolve().parent / f"{args.target}.py"
    print(f"=== 正在验收: {script_path.name} ===")

    try:
        mod = load_module(script_path)
        # 1. 先检查 compute_pd_torque 公式本身
        tau_test = float(mod.compute_pd_torque(q=0.5, dq=0.2, q_target=1.5, kp=20.0, kd=5.0, gravity_comp=3.0))
    except NotImplementedError as exc:
        print(f"[待完成] {exc}")
        return 1
    except Exception as exc:
        print(f"[FAIL] 公式调用出错: {exc}")
        return 1

    expected = 20.0 * (1.5 - 0.5) - 5.0 * 0.2 + 3.0  # 22.0
    if abs(tau_test - expected) > 1e-6:
        print(f"[FAIL] TODO 1 公式结果不对: 期望 {expected:.2f}, 实际 {tau_test:.2f}")
        return 1
    print(f"[OK] TODO 1 PD+重力补偿公式计算正确 ({tau_test:.2f} N·m)")

    # 2. 仿真测试：带重力补偿应精准停在 90°
    target = math.pi / 2
    try:
        res_with_g = mod.run_pendulum_pd(q_target=target, kp=30.0, kd=6.0, use_gravity_comp=True, duration_sec=4.0)
        res_no_g = mod.run_pendulum_pd(q_target=target, kp=25.0, kd=6.0, use_gravity_comp=False, duration_sec=4.0)
    except NotImplementedError as exc:
        print(f"[待完成] {exc}")
        return 1
    except Exception as exc:
        print(f"[FAIL] 仿真运行出错: {exc}")
        return 1

    checks_ok = True
    err_with_g = abs(res_with_g["final_q"] - target)
    if err_with_g > 0.02:
        print(
            f"[FAIL] 开启重力补偿后最终角度为 {math.degrees(res_with_g['final_q']):.2f}°，"
            f"距离 90° 误差过大（检查 TODO 2/3/4 是否正确读取 qpos/qvel/qfrc_bias）"
        )
        checks_ok = False
    else:
        print(f"[OK] 开启重力补偿后精准停在 {math.degrees(res_with_g['final_q']):.2f}° (误差 {math.degrees(err_with_g):.3f}°)")

    if abs(res_with_g["final_dq"]) > 0.05:
        print(f"[FAIL] 摆杆仍在明显晃动: final_dq={res_with_g['final_dq']:.3f} rad/s（检查阻尼项 -kd*dq）")
        checks_ok = False
    else:
        print(f"[OK] 摆杆已平稳静止: final_dq={res_with_g['final_dq']:.4f} rad/s")

    sag_no_g = target - res_no_g["final_q"]
    if sag_no_g < 0.05:
        print(f"[FAIL] 关闭重力补偿时未观察到预期下垂 (sag={math.degrees(sag_no_g):.2f}°)，请检查 TODO 3 的 if 条件")
        checks_ok = False
    else:
        print(f"[OK] 关闭重力补偿时观察到真实重力下垂 {math.degrees(sag_no_g):.2f}°，对比验证有效")

    if checks_ok:
        print("\n[PASS] 02_mj_pendulum_pd 全部验收通过！你已经掌握了机器人底层 PD 控制的核心直觉。")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
