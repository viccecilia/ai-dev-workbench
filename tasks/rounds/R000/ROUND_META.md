# ROUND-META

- round_code: R000
- blueprint_code: BP-WB-V4
- title: Workbench V4 母机自升级 R0
- goal: 固定母机主干，统一验证入口，补强 Round / Task Queue / Dashboard 最小闭环，为后续 Codex 多线程执行提供稳定底座。
- acceptance: 1) 验证服务命名统一；2) pycache 与运行态垃圾可清理；3) Round 状态可自动推进；4) Task Queue 支持优先级/依赖占位；5) Dashboard 可显示活跃轮次、质量分、阻塞数；6) Codex 结果可落库并触发验证。
- risk: 历史脚本命名冲突、旧任务结构残留、运行态数据库污染、UI 页面与服务层耦合过深。
