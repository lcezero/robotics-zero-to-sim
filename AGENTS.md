# AGENTS.md

Minimal, beginner-first robotics micro-labs spanning MuJoCo, ROS 2 Humble, Isaac Lab 2.2.1 (Sim2Sim), and LeRobot / VLA on an Ubuntu 22.04 + RTX 4090 server.

## Core Conventions
- **Zero-jump pedagogy**: Align every lab to official docs and classic textbooks (see `docs/ROADMAP.md`). Teach one core concept per lab; never jump straight to complex multi-DOF or multi-module systems without building the stepping stone first.
- **4-file micro-lab contract**: Every lab directory contains `README.md` (plain Chinese + official doc links), `solution.py` (50–120 lines, heavily commented), `starter.py` (3–5 guided `TODO` blanks), and `check.py` (automated pass/fail verifier).
- **Strict environment isolation**: Never install `mujoco` or `lerobot` into the server's preinstalled Isaac Sim / Isaac Lab or ROS 2 system Python. Use `.venv_mujoco` via `scripts/setup_server_env.sh`.
- **Keep Git lightweight (< 2 MB)**: Never commit `mujoco_menagerie` meshes, model weights, datasets, videos, or PNG outputs. Download assets on demand into `assets/` via `scripts/fetch_assets.sh`.
- **Cross-platform MuJoCo rendering**: Set `MUJOCO_GL=egl` (before importing `mujoco`) for headless Ubuntu servers; note `mjpython` for macOS interactive windows.

## Verification Commands
```bash
# Run all v0 self-checks (inside .venv_mujoco on server, or via `uv run` on macOS)
python 00_setup/check_env.py
python 01_mj_falling_box/check.py --target solution
python 02_mj_pendulum_pd/check.py --target solution
```
