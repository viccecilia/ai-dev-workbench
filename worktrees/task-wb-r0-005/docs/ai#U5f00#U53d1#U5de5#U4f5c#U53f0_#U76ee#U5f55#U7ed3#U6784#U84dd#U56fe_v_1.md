# AI 开发工作台：目录结构蓝图 v1

## 目标

本蓝图用于建立一个可持续迭代的本地 AI 开发工作台，支持：

- 系统蓝图文档沉淀
- 新想法收集
- 大模块规划
- 小任务执行
- 测试与回归
- 开发日志记录
- 自动版本快照与回档
- 后续开发控制台接入

本工作台不是业务系统本身，而是业务系统的“研发操作系统”。

---

# 一、建议目录结构

```text
AI_dev_workbench/
├─ README.md
├─ config/
│  ├─ project_config.json
│  ├─ snapshot_rules.json
│  └─ status_dictionary.json
│
├─ docs/
│  ├─ DADA_四端底层逻辑总蓝图_v1.md
│  ├─ DADA_四端数据库结构图与字段读写权限图_v1.md
│  ├─ DADA_订单生命周期泳道图_v1.md
│  ├─ DADA_四端页面表动作对照表_v1.md
│  ├─ DADA_UI_MASTER_SPEC.md
│  ├─ DADA_UI_COLOR_SYSTEM.md
│  ├─ STATE_DICTIONARY.md
│  ├─ FIELD_NAMING_RULES.md
│  ├─ TASK_DEPENDENCY_MAP.md
│  ├─ RISK_REGISTER.md
│  ├─ DOD.md
│  └─ IMPACT_MAP.md
│
├─ ideas/
│  ├─ inbox/
│  ├─ reviewed/
│  └─ rejected/
│
├─ epics/
│  ├─ EPIC_01_订单主链路.md
│  ├─ EPIC_02_车公司资源系统.md
│  ├─ EPIC_03_司机执行系统.md
│  ├─ EPIC_04_平台治理系统.md
│  └─ EPIC_05_财务结算系统.md
│
├─ tasks/
│  ├─ todo/
│  ├─ doing/
│  ├─ blocked/
│  ├─ review/
│  ├─ done/
│  └─ templates/
│
├─ tests/
│  ├─ TEST_INDEX.md
│  ├─ regression/
│  ├─ e2e/
│  ├─ manual/
│  └─ sql_checks/
│
├─ prompts/
│  ├─ prompt_差距分析.md
│  ├─ prompt_P0修复.md
│  ├─ prompt_UI对齐.md
│  └─ prompt_测试回归.md
│
├─ changelog/
│  ├─ daily/
│  ├─ milestones/
│  └─ decisions/
│
├─ snapshots/
│  ├─ auto/
│  ├─ manual/
│  ├─ branches/
│  └─ manifests/
│
├─ exports/
│  ├─ reports/
│  ├─ test_reports/
│  └─ task_exports/
│
├─ runtime/
│  ├─ dev_console.db
│  ├─ last_snapshot.json
│  └─ workbench_state.json
│
├─ scripts/
│  ├─ init_workbench.py
│  ├─ create_task.py
│  ├─ move_task.py
│  ├─ run_snapshot.py
│  ├─ save_test_result.py
│  ├─ export_status.py
│  └─ package_milestone.py
│
├─ archive/
│  ├─ tasks/
│  ├─ tests/
│  ├─ docs/
│  └─ ideas/
│
└─ ui/
   └─ dev_console.py
```

---

# 二、每个目录的职责

## 1. README.md

作用：
- 说明这个工作台怎么用
- 新成员或未来 AI 第一眼先看它
- 约定标准开发流程

---

## 2. config/

放项目级配置，不放业务代码。

### project_config.json
用于保存：
- 项目名称
- 主代码目录位置
- 主数据库位置
- 当前主分支名称
- 工作台版本

### snapshot_rules.json
用于保存：
- 哪些文件夹要打包
- 哪些文件夹排除
- 自动快照命名规则
- 里程碑快照命名规则

### status_dictionary.json
用于保存：
- booking_status
- execution_status
- settlement_status
- assignment_status
- task_status
- test_result_status

---

## 3. docs/

这是长期规则层，是 AI 最重要的上下文来源。

这里放：
- 系统蓝图
- 数据库结构
- 生命周期
- 页面动作对照
- UI 规范
- 状态字典
- 命名规则
- 风险登记
- 完成定义

原则：
- docs 放的是长期有效规则
- docs 不放短期临时任务

---

## 4. ideas/

这是新想法收集池。

### inbox/
新灵感、临时想法先扔这里。

### reviewed/
已评估过，有价值但暂未开发。

### rejected/
已确认不做或暂时不做。

原则：
- idea 不等于 task
- 先沉淀，再转 task

---

## 5. epics/

这是大模块层。

Epic 是中长期模块，不直接改代码。

例如：
- 订单主链路
- 司机执行系统
- 车公司资源系统
- 平台治理系统
- 财务结算系统

原则：
- Epic 管方向
- Task 管执行

---

## 6. tasks/

这是当前执行层。

建议分状态目录：
- todo
- doing
- blocked
- review
- done

### templates/
放任务模板。

每个任务文件建议包含：
- task_code
- title
- epic
- goal
- scope
- do_not_touch
- related_files
- related_tables
- tests_to_run
- done_definition

原则：
- 一个 task 只做一个闭环
- task 要小而明确

---

## 7. tests/

这是验证层。

建议分：
- regression/
- e2e/
- manual/
- sql_checks/

说明：
- manual 放人工点击验证
- e2e 放全链路测试
- sql_checks 放数据库验证语句模板
- regression 放每次都要回归的测试

---

## 8. prompts/

这是 AI 提示词库。

作用：
- 减少重复写提示词
- 固定分析方式
- 固定修复方式
- 固定回归方式

---

## 9. changelog/

这是人类可读历史层。

### daily/
日常开发日志。

### milestones/
大节点完成日志。

### decisions/
关键架构决策记录。

原则：
- SQL 适合结构化历史
- changelog 适合人看总结

---

## 10. snapshots/

这是版本快照层。

### auto/
自动快照包。

### manual/
手动触发的快照包。

### branches/
重大分支前的专用快照。

### manifests/
保存每个快照包含了哪些文件。

原则：
- 每个里程碑节点自动打包一次
- 每个大任务完成后可手动打包一次
- 快照文件名必须可读

建议命名：
- AUTO_2026-04-13_220530_TASK-003.zip
- MILESTONE_2026-04-13_订单主链路P0完成.zip
- BRANCH_2026-04-14_司机日历实验版.zip

---

## 11. exports/

导出报告层。

用于保存：
- 当前项目状态导出
- 测试报告导出
- 任务列表导出

适合拿给 AI 或人看。

---

## 12. runtime/

运行态数据层。

### dev_console.db
开发控制台自己的 SQLite 数据库。

### last_snapshot.json
记录最近一次快照信息。

### workbench_state.json
记录控制台当前状态，例如：
- 当前任务
- 当前模块
- 当前代码目录

---

## 13. scripts/

工具脚本层。

### init_workbench.py
初始化目录和数据库。

### create_task.py
快速生成任务文件。

### move_task.py
任务状态迁移。

### run_snapshot.py
自动打包当前项目。

### save_test_result.py
写入测试结果。

### export_status.py
导出项目状态摘要。

### package_milestone.py
生成里程碑版本包。

---

## 14. archive/

归档层。

历史任务、旧文档、旧想法可以丢这里，避免主目录混乱。

---

## 15. ui/

开发控制台本体。

### dev_console.py
本地 Streamlit 控制台入口。

---

# 三、推荐的开发流转

## 流转 A：新想法进入系统

```text
idea -> ideas/inbox -> 评估 -> epics 或 tasks
```

## 流转 B：正式开发

```text
docs/epics -> tasks/todo -> tasks/doing -> tests -> tasks/done -> archive
```

## 流转 C：版本快照

```text
开始大任务前 -> snapshot
完成大任务后 -> snapshot
完成里程碑后 -> package milestone
```

---

# 四、自动快照建议

## 触发时机

### 必须自动快照
- 任务状态从 doing -> done
- 里程碑标记完成

### 建议手动快照
- 开始大改前
- 开新分支前
- 重构前
- UI 大改前

## 快照内容

默认打包：
- docs/
- epics/
- tasks/
- tests/
- prompts/
- changelog/
- runtime/dev_console.db
- 主项目代码目录

排除：
- `.venv/`
- `__pycache__/`
- `.git/`
- 大型缓存文件
- 临时日志

## 快照 manifest 内容

每个 zip 对应一个 manifest 文件，保存：
- 快照名
- 创建时间
- 触发原因
- 当前任务
- 当前里程碑
- 包含文件数
- 备注

---

# 五、建议先做的最小可用版本

先不要一次性把所有目录都用满。

## V1 必须有
- docs/
- tasks/
- tests/
- snapshots/
- runtime/
- scripts/
- ui/

## V1 可先预留但不深做
- ideas/
- epics/
- changelog/
- exports/
- archive/

---

# 六、当前最适合你的落地顺序

## 第一步
先建立这套目录结构。

## 第二步
把已有核心文档放进 docs/。

## 第三步
把现有测试清单放进 tests/。

## 第四步
开始做 dev_console.db + dev_console.py。

## 第五步
加入自动快照脚本。

---

# 七、目录层面的关键规则

1. docs 永远是长期规则，不写短期状态
2. ideas 不直接改代码，必须先转 epic 或 task
3. task 必须小闭环
4. tests 必须和 task 绑定
5. snapshot 必须可回滚、可读、可追踪
6. runtime 只放运行态，不放业务代码
7. 所有自动化都先做半自动，不先做全自动

---

# 八、下一步

下一步应基于本蓝图，开始设计：

## 《开发控制台 V1 设计稿》

包括：
- 页面结构
- 功能模块
- 按钮动作
- 对应写入哪些 SQL 表
- 何时触发自动快照

