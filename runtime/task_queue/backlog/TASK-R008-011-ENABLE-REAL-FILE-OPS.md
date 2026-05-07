
# TASK-R008-011-ENABLE-REAL-FILE-OPS

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T12:15:33

Prompt Summary:
TASK-R008-011-ENABLE-REAL-FILE-OPS

目标：
让 Workbench 能真实执行本地文件操作，而不是只输出代码块。

必须检查：
1. 当前 executor 是否只是 LLM response saver
2. 是否有 apply_patch / write_file / execute_command 能力
3. 如果没有，必须增加一个 LocalFileOps 工具层

最低能力：
- mkdir
- write_text
- read_text
- exists
- list_dir
- run_command 可选

验收：
执行一次：
mkdir runtime/artifacts
write runtime/artifacts/real_file_ops_probe.txt
内容 REAL_FILE_OPS_OK
然后 list_dir 能看到它
read_text 能读出 REAL_FILE_OPS_OK
