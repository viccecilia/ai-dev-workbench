# Self-Dev 自动升级包使用说明

## 这次升级后，你最先看到的内容

1. **系统现在能干什么**
2. **如何升级**
3. **升级到了什么程度**
4. **系统最近观察到什么问题，又是怎么进化的**

## 新增文件

- `scripts/self_dev_observer.py`
- `ui/dev_console.py`

## 使用步骤

### 1. 覆盖文件
把本包中的 `scripts/` 和 `ui/` 文件复制到你的 `AI_dev_workbench/` 同路径下覆盖。

### 2. 确保表结构已升级
```bash
python scripts/create_self_dev_tables.py
```

### 3. 启动控制台
```bash
python -m streamlit run ui/dev_console.py
```

### 4. 运行自动观察器
在首页点击：

- `运行自动观察器`

它会自动：

- 扫描最近的执行结果 / 报告 / 测试输出
- 识别典型问题模式
- 自动写入 `incident_logs`
- 自动写入 `workbench_self_improvements`

## 当前自动识别的典型问题

- `no such table`
- `no such column`
- `database is locked`
- `UNIQUE constraint failed`
- `StreamlitDuplicateElementKey`

## 当前这套自动升级包已经做到的程度

### 已做到
- 自动观察最近问题
- 自动归类常见问题
- 自动生成工作台自身升级建议
- 首页按“能干什么 / 如何升级 / 升级到什么程度”展示

### 还没做到
- 基于成功率的多方案智能推荐
- 自动修改代码后再自动验收
- 自动把 git diff 转成自然语言修改摘要

## 下一轮最建议升级

1. 把 `FLOW-001` 最新结果接入首页
2. 把最近 git diff 自动总结为“修改结果摘要”
3. 把 `solution_patterns` 真正接入推荐逻辑
4. 给 `self_dev_observer.py` 增加更多问题规则

