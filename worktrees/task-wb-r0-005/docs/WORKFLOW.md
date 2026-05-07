# Recommended Workflow

## 最小可用闭环

1. 从 Task Center 选择当前任务
2. 调用 Planner 生成结构化计划
3. 根据计划生成 patch 建议
4. 人工确认并写入代码
5. 运行测试和扫描
6. 调用 Reviewer 判断完成度
7. 成功后写 solution_case 和 changelog
8. 打快照，进入下一个任务

## 不建议一上来全自动改代码

优先采用：
- AI 计划
- AI patch 建议
- 机器检测
- AI 验收
- 人工批准
