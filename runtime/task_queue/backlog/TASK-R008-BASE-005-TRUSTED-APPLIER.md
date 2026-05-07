
# TASK-R008-BASE-005-TRUSTED-APPLIER

Round: TASK-R008

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-30T15:02:54

Prompt Summary:
TASK-R008-BASE-005-TRUSTED-APPLIER

目标：
让 tool_call_action_applier 的结果 100% 可信，不再出现“假写入”。

必须实现：

1. 每次 write_file 后：

必须验证：
- os.path.exists(path)
- os.path.getsize(path) > 0

否则：
- 计入 failed_actions
- 不加入 written_files

---

2. ACTION_APPLY_RESULT.json 增加字段：

{
  "verified_writes": [],
  "verification_failed": []
}

---

3. 控制台输出必须区分：

[WRITE OK] + [VERIFY OK]
[WRITE OK] + [VERIFY FAIL]

---

4. 禁止：

- 只看 returncode
- 不验证文件
- 统计虚假成功

---

5. 测试：

用一个非法路径：

<write_to_file>
<path>scripts/forbidden_test.py</path>
<content>FAIL_TEST</content>
</write_to_file>

必须输出：
verification_failed

---

验收标准：

✔ 所有 written_files 都真实存在  
✔ verification_failed 能正确捕获失败  
✔ 不再出现“报告成功但文件不存在”
