# ROUND_LESSONS_TREE

## Lessons

### LESSON-0001 - Python service 必须使用 module 模式运行

- severity: medium
- reusable_score: 9
- problem_pattern: 使用 python scripts/xxx.py 运行跨模块 service 时，容易出现 ModuleNotFoundError: No module named 'scripts.xxx'
- root_cause: Python 将 scripts/ 目录当作当前运行根目录，导致项目根目录没有作为 package root 加入模块解析路径。
- solution_pattern: 统一使用 python -m scripts.xxx 的方式运行 Workbench service。
