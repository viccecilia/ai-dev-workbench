
# ASK-DADA-UI-QA-001

Round: DADAUI - R01

Goal:
修复司机端底部导航显示，并验证日历页可以进入。

State:
backlog

Created At:
2026-04-29T10:16:31

Prompt Summary:
切换当前 Active Patch。

当前任务不再是 R006-005 Governance Injection。
请暂停 R006-005。

新的 Active Patch：

TASK-DADA-UI-QA-001
Patch visual observer automation

本轮允许修改：
- scripts/ui_visual_observer.py

本轮禁止修改：
- 数据库
- 业务逻辑
- portal_carrier 页面逻辑
- 订单状态机
- 接单/撤单/结算逻辑

本轮目标：
基于现有 scripts/ui_visual_observer.py 扩展 carrier mode，
支持 Fleet 车公司端 11 个页面自动登录、自动截图、生成 VISUAL_REVIEW.md。

允许：
- Add mode=carrier
- Add carrier page list
- Add screenshot output path
- Add visual review report generation
TASK-DADA-UI-QA-001

请只修改 scripts/ui_visual_observer.py。

目标：
增加 mode=carrier。

要求：
1. 自动登录车公司端。
2. 依次进入并截图 11 个页面：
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

3. 截图输出：
runtime/screenshots/ROUND-DADA-FLEET-UI-001/

4. Review 输出：
runtime/visual_review/ROUND-DADA-FLEET-UI-001/VISUAL_REVIEW.md

5. VISUAL_REVIEW.md 记录：
- 页面是否打开成功
- 是否截图成功
- 是否空白页
- 是否 HTML 源码裸露
- 是否明显布局挤压

禁止修改：
- 数据库
- 业务逻辑
- portal 页面
- 状态机
- 接单撤单结算逻辑
