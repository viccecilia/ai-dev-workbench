# GOVERNANCE RULES

# PERMANENT_RULES

- Do not scan full repo unless explicitly required.
- Do not rewrite unrelated modules.
- Prefer local patch over architecture rewrite.
- Preserve working systems.
- Minimize blast radius.
- Do not modify database unless explicitly required.
- Do not modify UI unless explicitly required.


# BLUEPRINT_RULES

Current Phase: R006

Focus:
- Queue
- Governance
- Automation

Avoid:
- UI redesign
- New execution engines
- Product expansion
- Architecture rewrite


# ROUND_RULES

Current Round: R006 Governance Layer

Allowed:
- Build governance files
- Inject governance into prompts

Forbidden:
- Modify queue engine
- Modify execution engine
- Modify context brain
- Scan full repo


# TEMP_RULES

Active Patch:
R006-005 Governance Injection

Rules:
- Only patch prompt injection.
- Do not create new architecture.
- Do not touch unrelated files.

----------------------------

# SYSTEM CONTEXT


# ROUND_BOOTSTRAP

Generated At:
2026-04-28T20:54:34.822471

---

## Current Phase
R005 Context Brain

---

## Current Blueprint
See CURRENT_BLUEPRINT.md

---

## Known Capabilities
- Execution engine routing
- Result artifact ingestion
- Code review pipeline
- Visual review pipeline
- Prompt generation
- Task isolation
- Artifact isolation

## Recent Failures
- Retry Exists: retry_plan.json
- Retry Exists: RETRY_PLAN.md
- Do not modify Streamlit session_state after widget creation
- Do not allow task routing drift
- Do not create hallucinated UI rewrites
- Do not pollute prompt context

## Last Round Summary
No previous round summary found.

---

## Recommended Next Task
TASK-R005-002-CONTEXT-BRAIN-TAB

---

## Guardrails
- Do not hallucinate React UI
- Do not rewrite unrelated modules
- Do not break routing
- Do not mutate session state incorrectly


----------------------------

# CURRENT TASK

TASK-DADA-UI-QA-001

目标：
基于现有 scripts/ui_visual_observer.py，扩展 DaDa Fleet Carrier 多页面自动 UI 验证能力。

要求：
1. 不新建另一套截图系统，只扩展现有 ui_visual_observer.py。
2. 增加 mode=carrier。
3. 支持自动登录车公司端。
4. 登录后依次进入并截图：
   - 总览
   - 订单大厅
   - 订单录入
   - 我的订单
   - 调度中心
   - 派车日历
   - 执行地图
   - 资源管理
   - 财务结算
   - 事故处理
   - 设置
5. 截图输出到：
   runtime/screenshots/ROUND-DADA-FLEET-UI-001/
6. 生成：
   runtime/visual_review/ROUND-DADA-FLEET-UI-001/VISUAL_REVIEW.md
7. 检查并记录：
   - 页面是否打开成功
   - 是否空白页
   - 是否有 HTML 源码裸露
   - 是否明显布局挤压
   - 是否截图成功

禁止：
- 修改数据库
- 修改业务逻辑
- 修改订单/接单/撤单/结算逻辑
- 修改 portal_carrier 页面业务代码

验收：
运行后能得到 11 张 Fleet 页面截图 + VISUAL_REVIEW.md。
