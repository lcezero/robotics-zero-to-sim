# Kickoff Handoff: `robotics-zero-to-sim` (v0)

## Goal & Non-Goals
- **Goal**: Give a rusty coding beginner a lightweight GitHub repository (`< 2 MB`) that clones cleanly onto an Ubuntu 22.04 + RTX 4090 server (with preinstalled Isaac Sim 5.0, Isaac Lab 2.2.1, ROS 2 Humble, `/root/hello-robot`) and builds robotics fluency in small, verifiable 30–60 minute demos across **MuJoCo → ROS 2 → Isaac Lab (RL + Sim2Sim) → LeRobot / VLA**.
- **Non-Goals (deferred past v0)**:
  - No 6/7-DOF Jacobian IK, ROS 2 bridge, Isaac Lab RL training, or LeRobot training in v0 (those are Stages 1.3–4).
  - No heavy meshes, weights, or datasets committed to Git.
  - Keep separate from the university-level `isaac-rl-course` repo.

## Locked Stack & Authoritative References
- **Stage 0–1 (v0)**: `mujoco` + `numpy` + `pillow` + `matplotlib` in isolated `.venv_mujoco`.
- **Official references**:
  - MuJoCo Python docs (`mujoco.readthedocs.io/en/stable/python.html`) & official `tutorial.ipynb`
  - *Modern Robotics* (Lynch & Park, Ch. 11 single-DOF PD control)
  - MIT 6.4210 *Robotic Manipulation* (Tedrake)
  - ROS 2 Humble official tutorials + FishROS `d2l-ros2`
  - Isaac Lab 2.2.x official docs + `unitree_rl_gym` Sim2Sim deployment
  - Hugging Face `lerobot` official docs (`pusht`, `gym_aloha`, `smolvla`, `pi0`/`pi0.5`)

## Shared Lab Contract
Every micro-lab (`NN_<topic>/`) implements:
1. `README.md` — 1 core concept, plain-Chinese explanation, official doc links, exact run commands.
2. `solution.py` — complete runnable reference (supports both `--headless` offscreen render/output and optional desktop viewer).
3. `starter.py` — beginner hands-on template with 3–5 clear `TODO` blocks.
4. `check.py` — CLI verifier (`--target starter` by default, `--target solution` for CI/smoke check) reporting human-friendly pass/fail diagnostics.

## v0 Verification Gate
All three must pass cleanly with zero warnings/errors:
1. `bash -n scripts/setup_server_env.sh && bash -n scripts/fetch_assets.sh`
2. `python 00_setup/check_env.py`
3. `python 01_mj_falling_box/check.py --target solution` and `python 02_mj_pendulum_pd/check.py --target solution`
4. `starter.py` runs without syntax errors and fails gracefully on uncompleted `TODO` checks.
