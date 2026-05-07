
# TASK-R008-BASE-TEST-FILE-CREATION

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T16:48:15

Prompt Summary:
TASK-R008-BASE-TEST-FILE-CREATION

目标：
验证 Workbench 能真实创建文件夹和多种类型文件。

必须执行（严格按步骤）：

1. 创建目录：

runtime/test_creation/

（如果不存在必须自动创建）

---

2. 创建以下3个文件：

A. runtime/test_creation/test_file.py
内容：
OK

B. runtime/test_creation/test_file.json
内容：
{"status": "OK"}

C. runtime/test_creation/test_file.md
内容：
OK

---

3. 所有写入必须通过：

scripts/local_action_runner.py write_file

禁止：
- 直接写文件
- 只打印成功
- 不调用 runner

---

4. 执行完成后必须验证：

逐个检查：

- 文件是否存在
- 文件内容是否正确

---

5. 输出：

runtime/action_apply/TEST_CREATION_RESULT.json

格式：

{
  "folder_created": true,
  "files": [
    {"path": "...", "exists": true, "content_ok": true}
  ]
}

---

验收标准：

必须能在本地执行：

type runtime\test_creation\test_file.py
type runtime\test_creation\test_file.json
type runtime\test_creation\test_file.md

输出分别为：

OK
{"status": "OK"}
OK
