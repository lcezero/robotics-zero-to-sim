#!/usr/bin/env bash
set -euo pipefail

# 在本仓库内创建独立隔离的 MuJoCo 学习环境（.venv_mujoco）
# 不会修改系统 Python、ROS 2 Humble 或服务器预装的 Isaac Sim / Isaac Lab 环境。

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${REPO_ROOT}/.venv_mujoco"

echo "=== [1/4] 检查 Python 环境 ==="
if ! command -v python3 >/dev/null 2>&1; then
  echo "[错误] 未找到 python3，请先确认服务器已安装 Python 3.10+。"
  exit 1
fi
python3 --version

echo "=== [2/4] 创建独立虚拟环境: ${VENV_DIR} ==="
if [ ! -d "${VENV_DIR}" ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv "${VENV_DIR}"
  else
    if ! python3 -m venv "${VENV_DIR}"; then
      echo "[提示] python3 -m venv 失败，通常是因为 Ubuntu 缺少 python3-venv 包。"
      echo "       可先运行: sudo apt-get update && sudo apt-get install -y python3-venv"
      exit 1
    fi
  fi
else
  echo "虚拟环境已存在，跳过创建。"
fi

echo "=== [3/4] 安装轻量基础依赖 (mujoco, numpy, pillow, matplotlib) ==="
if command -v uv >/dev/null 2>&1; then
  uv pip install --python "${VENV_DIR}/bin/python" mujoco numpy pillow matplotlib
else
  "${VENV_DIR}/bin/pip" install --upgrade pip
  "${VENV_DIR}/bin/pip" install mujoco numpy pillow matplotlib
fi

echo "=== [4/4] 运行 Stage 0 环境自检 ==="
"${VENV_DIR}/bin/python" "${REPO_ROOT}/00_setup/check_env.py"

echo ""
echo "全部准备就绪！每次新开终端请先执行："
echo "  cd ${REPO_ROOT}"
echo "  source .venv_mujoco/bin/activate"
