# Codex Task Brief

Round: `ROUND-CODEX-20260507093132`

## Round Goal

# ROUND-CODEX-20260507093132

Goal ID: `GOAL-UI-20260507093132`

Goal Name: 本轮任务:

Execution Mode: `codex`

User task:

```text
本轮任务:
执行任务:
创建目录：
sandbox_projects/china_charter_miniapp_demo/
目录结构：
sandbox_projects/china_charter_miniapp_demo/
  index.html
  styles.css
  README.md
页面内容要求：
1. 首页标题：
   日本包车｜中文司机｜自由行定制
2. 核心卖点：
   - 机场接送
   - 京都 / 大阪 / 奈良包车
   - 中文客服
   - 明码报价
   - 微信咨询
3. 表单区：
   - 出发城市
   - 目的地
   - 用车日期
   - 人数
   - 行李数
   - 微信号
   - 备注
   - 提交咨询按钮
4. 页面风格：
   - 移动端优先
   - 类小程序卡片风格
   - 白底
   - 绿色主色
   - 圆角卡片
   - 按钮明显
5. README.md 写明：
   - 项目用途
   - 文件结构
   - 如何本地打开
   - 后续可接入微信 / 后端 / 订单系统
测试任务:
1. 确认 index.html 存在
2. 确认 styles.css 存在
3. 确认 README.md 存在
4. index.html 能引用 styles.css
5. 页面中包含“日本包车”“微信咨询”“提交咨询”
协作验收任务:
确认 Workbench 能驱动 Codex：
- 创建新项目目录
- 创建多个文件
- 完成一个可打开的 HTML 页面
- 输出完整 Codex evidence bundle
- Gate accepted
允许修改:
sandbox_projects/china_charter_miniapp_demo/
禁止修改:
scripts/
ui/
repo/
runtime/kernel/
数据库
已有业务代码
必须运行的验证:
python -B - <<'PY'
from pathlib import Path
root = Path("sandbox_projects/china_charter_miniapp_demo")
assert (root / "index.html").exists()
assert (root / "styles.css").exists()
assert (root / "README.md").exists()
html = (root / "index.html").read_text(encoding="utf-8")
assert "styles.css" in html
assert "日本包车" in html
assert "微信咨询" in html
assert "提交咨询" in html
print("miniapp_demo_ok")
PY
完成定义:
✔ 新项目目录创建成功
✔ index.html / styles.css / README.md 存在
✔ 页面可本地打开
✔ 内容符合国内散客包车咨询场景
✔ Codex 输出完整结果包
✔ Workbench observer 记录真实文件变化
✔ Gate accepted
输出格式:
- 修改了什么
- 每个任务状态
- 验证结果
- 协作验收结果
- 未完成/风险
- 下一轮建议
```

Expected output requested by user/goal:

```text
runtime/test_creation/ui_task_20260507093132.txt
```


## Tasks

# TASK LIST

- TASK-CODEX-20260507093132
- execution_mode: codex

## Execution Task

Use Codex to complete the user-submitted task described in `ROUND_GOAL.md`.

## Test Task

Run the smallest relevant verification for the change. If the task cannot be safely executed, write a blocked result with the reason.

## Acceptance Task

Write the required Codex output package and wait for Workbench intake, verification, and Gate.


## Allowed Scope

# Allowed Scope

The generated Codex round must respect the user's requested scope and the repository safety policy.

Target scope from the UI goal:

```text
runtime/test_creation/
```

Expected output:

```text
runtime/test_creation/ui_task_20260507093132.txt
```


## Forbidden Scope

# Forbidden Scope

Do not modify:

- scripts/
- ui/
- runtime/kernel/
- *.db

Do not write API keys, databases, `runtime/kernel/`, or unrelated business code.


## Verification Plan

# Verification Plan

- Codex must produce `RESULT.json`, `PATCH_SUMMARY.md`, `TEST_OUTPUT.md`, `CONCLUSION.md`, `ROUND_SUMMARY.md`, and task results.
- Workbench must intake the Codex output package.
- Workbench verification must pass.
- Gate must pass before the next round can start.


## Acceptance Criteria

# Acceptance Criteria

- target file exists
- target file contains GOAL-UI-20260507093132

- Codex output package exists.
- Workbench Gate marks this round accepted.


## Required Output

Codex should write or update:

```text
runtime/results/ROUND-CODEX-20260507093132/RESULT.json
runtime/results/ROUND-CODEX-20260507093132/PATCH_SUMMARY.md
runtime/results/ROUND-CODEX-20260507093132/CONCLUSION.md
runtime/results/ROUND-CODEX-20260507093132/TEST_OUTPUT.md
```
