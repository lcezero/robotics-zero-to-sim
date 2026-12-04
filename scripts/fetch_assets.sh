#!/usr/bin/env bash
set -euo pipefail

# 按需从 Google DeepMind 官方 mujoco_menagerie 稀疏拉取单个机器人模型，
# 避免把整个几百 MB 的资产库下到本地或提交到 GitHub。
# 用法示例：bash scripts/fetch_assets.sh universal_robots_ur5e

ROBOT_NAME="${1:-universal_robots_ur5e}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${REPO_ROOT}/assets/mujoco_menagerie"

mkdir -p "${REPO_ROOT}/assets"

if [ ! -d "${TARGET_DIR}/.git" ]; then
  echo "=== 初始化稀疏克隆 mujoco_menagerie（仅下载指定机器人）==="
  git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/google-deepmind/mujoco_menagerie.git "${TARGET_DIR}"
fi

echo "=== 按需拉取机器人目录: ${ROBOT_NAME} ==="
git -C "${TARGET_DIR}" sparse-checkout add "${ROBOT_NAME}"

if [ -f "${TARGET_DIR}/${ROBOT_NAME}/scene.xml" ]; then
  echo "[OK] 已就绪: ${TARGET_DIR}/${ROBOT_NAME}/scene.xml"
else
  echo "[警告] 未找到 ${TARGET_DIR}/${ROBOT_NAME}/scene.xml，请检查机器人目录名是否正确。"
  echo "       常见可用目录: universal_robots_ur5e, franka_emika_panda, unitree_go2, aloha"
  exit 1
fi
