# Stage 0：环境自检与 5 分钟热身

> **本节只做 1 件事**：确认你服务器上的独立 MuJoCo 虚拟环境能正常跑物理计算和离屏渲染出图，且完全不干扰系统自带的 Isaac Lab / ROS 2。

## 一、运行环境自检

```bash
source .venv_mujoco/bin/activate
python 00_setup/check_env.py
```

看到 `[PASS] Stage 0 环境全部通过！`，并在 `outputs/00_env_check.png` 里生成了一张测试图，就说明环境彻底通了！

## 二、新手忘记 Linux / Git 命令时的 6 行速查表

| 场景 | 命令 | 作用 |
| :--- | :--- | :--- |
| 我现在在哪个目录？ | `pwd` | 显示当前路径 |
| 这个目录里有什么文件？ | `ls -la` | 列出所有文件（含隐藏文件） |
| 回到仓库根目录 | `cd ~/robotics-zero-to-sim` | 按你克隆的实际路径切换 |
| 看看我改了哪些文件 | `git status` | 检查本地改动，不修改任何东西 |
| 拉取最新发布的下一批实验 | `git pull` | 从 GitHub 同步更新 |
| 把某个 `starter.py` 恢复原样 | `git checkout -- 01_mj_falling_box/starter.py` | 写乱了随时一键还原 |
