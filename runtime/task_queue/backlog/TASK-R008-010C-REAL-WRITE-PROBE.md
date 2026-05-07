
# TASK-R008-010C-REAL-WRITE-PROBE

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T12:13:16

Prompt Summary:
TASK-R008-010C-REAL-WRITE-PROBE

目标：
验证系统是否具备真实文件写入能力（创建、覆盖、可见）。

禁止：
- 只输出代码
- 只写说明
- 模拟执行
- 不落地文件

----------------------------------

必须执行：

Step 1：列出当前 artifacts 目录

运行：
dir runtime\artifacts

输出完整列表

----------------------------------

Step 2：创建新文件

执行：
python -c "open('runtime/artifacts/test_real_write_001.txt','w').write('REAL_TEST_001')"

----------------------------------

Step 3：验证文件存在

运行：
dir runtime\artifacts

必须能看到：
test_real_write_001.txt

----------------------------------

Step 4：读取内容

运行：
type runtime\artifacts\test_real_write_001.txt

必须输出：
REAL_TEST_001

----------------------------------

Step 5：覆盖写

执行：
python -c "open('runtime/artifacts/test_real_write_001.txt','w').write('REAL_TEST_OVERWRITE')"

----------------------------------

Step 6：再次读取

运行：
type runtime\artifacts\test_real_write_001.txt

必须输出：
REAL_TEST_OVERWRITE

----------------------------------

Step 7：调用 ExecutionEngine

执行：
python -c "from runtime.execution_engine import ExecutionEngine; ExecutionEn
