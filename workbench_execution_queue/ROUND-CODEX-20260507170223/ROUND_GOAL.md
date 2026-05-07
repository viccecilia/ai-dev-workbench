# ROUND-CODEX-20260507170223

Goal ID: `GOAL-UI-20260507170223`

Goal Name: 创建一个新的 Codex 测试 round。

Execution Mode: `codex`

User task:

```text
创建一个新的 Codex 测试 round。
项目路径：
sandbox_projects/showcase_page_v1/
创建文件：
- index.html
- styles.css
- README.md
主题：
Workbench HTML 展示页面
页面目标：
做一个静态 HTML 展示页，用来介绍 Workbench 的能力和执行闭环。
页面内容必须包含：
1. 首屏标题：AI Dev Workbench
2. 一段简介：说明它可以从任务输入开始，生成 round，调用 Codex，观察文件变化，执行 verification，并通过 Gate 给出最终结论
3. 一个“执行流程”区域，展示这些步骤：
   - 任务录入
   - Round 生成
   - Codex 执行
   - codex_output 生成
   - Observer 文件变化
   - Verification 验证
   - Scope Scanner 范围检查
   - Gate 判定
   - Queue 最终收敛
4. 一个“状态说明”区域，展示：
   - 等待
   - 运行中
   - 完成
   - 失败
   - 跳过
5. 一个“适合场景”区域，列出 4 个使用场景
6. 一个 FAQ 区域
重点验证：
- Codex 能真实创建新文件夹和 3 个文件
- UI_ACTIVE_RUN 锁定本轮 round
- Dashboard 局部刷新能显示阶段变化
- observer 只把本项目文件归为 task_changed_files
- scope scanner 只检查 sandbox_projects/showcase_page_v1/
- Gate 最终 accepted，或给出明确失败原因
- queue 最终不能停留 running
禁止：
- 不改 ui/
- 不改 tests/
- 不改 scripts/
- 不改 runtime/kernel/
- 不改数据库
- 不接服务器
- 不做并发
- 不接外部 API
- 不改 Workbench 自身代码
重点是：每次都换一个新目录，比如：
sandbox_projects/showcase_page_v1/
sandbox_projects/showcase_page_v2/
sandbox_projects/showcase_page_v3/
```

Expected output requested by user/goal:

```text
sandbox_projects/showcase_page_v1/index.html
```
