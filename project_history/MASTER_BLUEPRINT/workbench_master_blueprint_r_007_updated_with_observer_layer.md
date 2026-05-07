# WORKBENCH MASTER BLUEPRINT — R007 UPDATED

更新时间：2026-04-29  
状态：**当前唯一主蓝图（替换旧 R4/R5/R007 pause 文档）**

---

# 一、系统最终定位

Workbench 不是：

- AI IDE
- Auto Debug Tool
- 单 Agent
- 一句话创业机

Workbench 的真实定位：

```text
AI Software Organization Operating System
```

长期目标：

```text
Build AI-native software organization OS
Build DaDa dispatch infrastructure
最终形成可复制产品工厂
```

---

# 二、系统总架构（最新版）

```text
Human（Observer / Strategic Reviewer）
↓
ChatGPT（战略层）
↓
Workbench（组织调度层）
↓
Governance / Validator / Goal Engine / Observer
↓
Codex / DeepSeek / OpenAI（执行层）
↓
Result Scanner
↓
Memory Layer
↓
Next Round Decision
```

---

# 三、Memory Layer（长期记忆层）

```text
memory/
├── blueprint/
├── lessons/
├── releases/
├── skills/
├── external_knowledge/
├── failed_experiments/
└── product_patterns/
```

---

# 四、Context Brain（R005 已完成）

每轮自动读取：

- CURRENT_BLUEPRINT
- CAPABILITY_INDEX
- BORROWABLE_SKILLS
- PROBLEM_SOLVING_OS
- RECENT_FAILURES
- LAST_ROUND_SUMMARY

输出：

```text
ROUND_BOOTSTRAP.md
```

作用：防止系统失忆。

---

# 五、Queue OS（R006 已完成）

状态流：

```text
backlog → ready → running → completed / blocked
```

负责：

- task queue
- phase queue
- execution ordering

---

# 六、Governance OS（R006 已完成）

规则：

- PERMANENT_RULES
- BLUEPRINT_RULES
- ROUND_RULES
- TEMP_RULES

Prompt 注入顺序：

```text
Governance → Context → Current Task
```

---

# 七、Pre-Execution Validator（R006 已完成）

核心文件：

```text
scripts/pre_execution_validator.py
```

阻止：

- full repo scan
- wrong file targeting
- missing governance
- missing context

---

# 八、Execution Layer（已完成）

支持：

- Codex
- DeepSeek
- OpenAI
- Manual execution

输出：

- result.json
- patch_summary.md
- conclusion.md
- screenshots/

---

# 九、Result Scanner（已完成）

核心：

```text
scripts/scan_codex_results.py
```

输入：

```text
worktrees/task-*/
```

输出：

```text
runtime/feedback/latest_result.json
runtime/feedback/LATEST_EXECUTION_FEEDBACK.md
```

---

# 十、Verification Brain（已完成基础版）

能力：

- DB verifier
- UI comparator
- patch safety
- lesson writer
- round handoff

输出：

- DB_VERIFY_REPORT.md
- UI_COMPARE_REPORT.md
- LESSONS_LEARNED.md
- NEXT_ROUND.md

---

# 十一、Product Handoff Layer（R007-001 已完成）

ChatGPT 输出：

- PRODUCT_BLUEPRINT.md
- MVP_SCOPE.md
- ROUND_PLAN.md
- TASK_TREE.json

Workbench 输出：

- EXECUTION_QUEUE.json
- CURRENT_PHASE_STATUS.md
- EXECUTION_READY_REPORT.md

---

# 十二、当前正在开发：R007-002 Goal State Engine

核心文件：

```text
scripts/goal_state_engine.py
```

输出：

```text
runtime/goal_state/
├── GOAL_STATE.json
├── POSITION_REPORT.md
└── EXECUTION_BOUNDARY.md
```

解决：

- Premature Completion
- Over Execution
- Position Blindness

判断：

- 当前 task 是否完成
- 当前 phase 是否完成
- 是否允许进入下一轮

---

# 十三、新增：R007-003 Observer / Flight Recorder Layer

这是本次新增的重要升级。

定位：

```text
Workbench 黑匣子 + 行为审计 + 回档系统
```

核心目录：

```text
runtime/observer/
├── ACTION_TIMELINE.md
├── LATEST_DRIFT_REPORT.md
├── LATEST_FILE_CHANGES.json
├── ROLLBACK_MANIFEST.json
└── snapshots/
```

核心能力：

### 1. 自动 Snapshot
任务开始前自动保存。

### 2. 文件变更记录
记录修改文件。

### 3. 行为轨迹记录
记录：

- 执行命令
- 任务路径
- 输出结果

### 4. Drift Detection
检测：

- 超范围修改
- 无意义扫描
- 重构失控
- 偏离 blueprint

### 5. Rollback
支持快速回档。

### 6. 最短路径监督
确保：

```text
最快路径
最小修改
最高验证率
```

---

# 十四、完整执行闭环（最新版）

```text
Human
↓
ChatGPT
↓
Workbench Queue
↓
Governance
↓
Validator
↓
Goal Engine
↓
Observer Layer
↓
Codex Execution
↓
Scanner
↓
Verification
↓
Memory
↓
Next Round
```

---

# 十五、当前真实进度

✅ R005 Context Brain 完成  
✅ R006 Queue/Governance/Validator 完成  
✅ Result Scanner 完成  
✅ Product Handoff 完成  

当前：

```text
R007-002 Goal State Engine
```

下一步：

```text
R007-003 Observer Layer
```

---

# 十六、当前唯一任务原则

不要：

- 重写架构
- 新开 multi-agent
- 自动创业
- 重做旧功能

只做：

```text
让系统更稳定
让系统更可控
让系统更可回滚
让系统更接近 autonomous software organization
```

---

# 十七、一句话定义

```text
Know everything.
Run lightly.
Verify aggressively.
Remember permanently.
Observe continuously.
Scale repeatedly.
```

