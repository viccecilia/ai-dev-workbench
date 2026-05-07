# R000 自升级任务包

这是 Workbench V4 的第一轮“母机自升级”任务包。

## 本轮目标
- 先固化母机主干，不追求一次性全自动
- 让 Workbench 先具备“知道自己跑到哪里了”的能力
- 为后续 Codex 多线程自动分发与自动验收打底

## 建议执行顺序
1. TASK-WB-R0-001 统一验证服务命名
2. TASK-WB-R0-002 清理运行态垃圾与 pycache
3. TASK-WB-R0-003 Round 状态自动推进
4. TASK-WB-R0-004 Task Queue 补优先级与依赖占位
5. TASK-WB-R0-005 Codex 结果回传规范化
6. TASK-WB-R0-006 Dashboard 状态机首页 V1
7. TASK-WB-R0-007 Verification 说明增强
8. TASK-WB-R0-008 R0 验收与归档脚本

## 导入建议
- 先将本目录中的 task md 导入 Workbench
- 每完成一个 task，写入 result.json/result.md
- Workbench 验证通过后再推进下一个 task
