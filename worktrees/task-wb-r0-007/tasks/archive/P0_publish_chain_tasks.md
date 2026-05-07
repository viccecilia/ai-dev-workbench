
# DaDa Platform – P0 主链路修复任务单

## 目标
打通 **旅行社发布 → 车公司订单大厅可见** 的主业务链路。

当前系统状态：
- orders 表写入曾成功
- order_pool 未同步
- marketplace 未显示订单

完成本任务组后，将实现：

旅行社端 → 车公司端 **完整发布链路**

```
旅行社发布订单
→ orders
→ order_pool
→ 车公司 marketplace 可见
```

---

# TASK-P0-002
## 修复建单入口 `_insert_order_dynamic`

### 文件
portal_agency/publish_page.py

### 当前问题
- record missing company_abbr
- sqlite3.Row object has no attribute get
- tuple object has no attribute get
- UNIQUE constraint failed: orders.order_code

### 修改要求

1. 统一 record 输入类型

```
sqlite3.Row → dict(row)
tuple → 根据列名转 dict
dict → 直接使用
```

2. company_abbr 兜底逻辑

优先级：

```
company_abbr
agency_abbr
company_code
company表查询
```

3. order_code 唯一生成

建议加入：

- timestamp
- random
- sequence

4. 发布成功后写入正确状态

字段示例：

```
status_main = 已发布待接单
publish_status = 已发布
pool_status = open
is_publishable = 1
published_at = now()
```

### 完成定义

flow test:

```
create_order = ok
orders_exists = ok
```

---

# TASK-P0-003
## 打通 orders → order_pool 同步

### 目标

确保发布后的订单进入 `order_pool`

当前问题：

```
orders_exists = true
order_pool_exists = false
marketplace_visible = false
```

### 修改要求

在发布逻辑中加入：

```
sync_order_to_pool(order_id)
```

或

```
publish_order_to_pool(order_code)
```

确保写入：

```
order_pool
```

### 完成定义

flow test:

```
order_pool_exists = ok
order_pool_status = ok
```

---

# TASK-P0-004
## 统一发布状态字段

当前状态：

```
status_main = 待发布
pool_status = not_pooled
publish_status = 待发布
is_publishable = 0
```

需要统一为：

```
status_main = 已发布待接单
pool_status = open
publish_status = 已发布
is_publishable = 1
published_at = now()
```

并检查：

```
list_marketplace_orders
```

过滤条件是否一致。

### 完成定义

```
marketplace_visible = ok
```

---

# TASK-P0-005
## 修复 Workbench Flow Test

### 当前问题

cleanup 失败：

```
no such column: order_id
```

### 修改要求

1. cleanup 不写死字段

先执行：

```
PRAGMA table_info(table_name)
```

再决定删除字段。

2. 测试订单编码唯一

建议：

```
TEST + timestamp
```

3. 测试报告分层输出

```
create_order
orders_exists
order_pool_exists
marketplace_visible
```

### 完成定义

Flow test 可稳定运行。

---

# P0 完成后的系统能力

完成上述任务后：

## 打通链路

```
旅行社发布
→ orders
→ order_pool
→ 车公司 marketplace 可见
```

车公司可以看到订单并准备接单。

---

# 下一阶段（P1）

完成 P0 后进入 P1：

## 车公司 → 司机端链路

```
车公司接单
→ carrier_accept
→ dispatch_assignments
→ 分配司机
→ 司机端看到订单
→ 执行状态回传
```

---

# P0 成功标志

Flow Test 全部通过：

```
create_order = ok
orders_exists = ok
order_pool_exists = ok
marketplace_visible = ok
```

系统第一条主业务闭环完成。
