# Self-Improving Dev Workbench 升级包使用说明

## 这次升级包含什么

本升级包不是重做工作台，而是在你现有 `AI_dev_workbench` 基础上增强三部分：

1. **升级 `ui/dev_console.py`**
   - 首页改成“高层摘要 + 折叠过程”的方式
   - 直接展示 API 开关、当前阶段、主任务、最近修改文件、最近结果、推荐方案
   - 把你现成的阶段主干 / 阶段执行 / 阶段运行面板重新挂到总控台底部

2. **新增自进化数据库能力**
   - `incident_logs`
   - `pdca_cycles`
   - `workbench_self_improvements`
   - `recommendation_rules`

3. **新增统一状态/推荐服务**
   - `scripts/workbench_mode_service.py`
   - `scripts/self_improver_service.py`
   - `scripts/create_self_dev_tables.py`

---

## 需要复制覆盖的文件

把升级包中的文件复制到你的 `AI_dev_workbench` 同名目录：

```text
AI_dev_workbench/
├─ ui/
│  └─ dev_console.py
├─ scripts/
│  ├─ workbench_mode_service.py
│  ├─ create_self_dev_tables.py
│  └─ self_improver_service.py
└─ docs/
   └─ SELF_DEV_UPGRADE_APPLY_GUIDE.md
```

---

## 复制后先执行一次数据库初始化

在 `AI_dev_workbench` 根目录执行：

```bash
python scripts/create_self_dev_tables.py
```

如果成功，你会看到类似：

```text
OK: self-dev tables ensured at .../runtime/dev_console.db
```

---

## 启动方式

```bash
python -m streamlit run ui/dev_console.py
```

---

## 升级后的首页会显示什么

### 顶部固定看板
- 模式开关
- API 开关状态
- 当前阶段
- 当前任务

### 第一屏核心信息
- 当前阶段主任务
- 任务文件与说明
- 本轮修改了哪些文件
- 修改结果是什么
- 问题经验与推荐方案

### 折叠区
- 运行态日志
- 快照与测试
- 现有阶段面板

---

## 这次升级包的定位

这次不是把工作台做成“自动乱跑的系统”，而是先把它做成：

- **可看清当前局面**
- **可沉淀经验**
- **可归类问题**
- **可推荐方案**
- **可把工作台自身改进项单独记录**

也就是：

```text
修目标项目
+ 记问题
+ 记方案
+ 记 PDCA
+ 记工作台自身升级项
```

---

## 下一步最值得继续做的 4 件事

1. 把现有报错自动写进 `incident_logs`
2. 每轮任务完成后自动写一条 `pdca_cycles`
3. 把 `code_change_records.note` 强制变成“文字化修改摘要”
4. 给 `recommendation_rules` 做初始种子规则

---

## 推荐你先人工录入的 5 类问题模式

1. `database is locked`
2. `no such column`
3. `StreamlitDuplicateElementKey`
4. `dispatch_assignments 未正式落表`
5. `司机取单链路错误（未走 binding -> assignment -> orders）`

这样推荐中心会很快开始有用。
