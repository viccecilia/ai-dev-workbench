### TASK-P0-PUB-002 修复 publish_page 建单入口稳定性
状态: todo
模块: publish_chain
优先级: P0
FlowCode: FLOW-001

目标
修复 portal_agency.publish_page._insert_order_dynamic 的输入适配与 company_abbr 兜底问题，让建单入口稳定可测。

说明
当前 flow test 多次出现 record missing company_abbr、sqlite3.Row 没有 get、tuple 没有 get、order_code 唯一约束冲突。需要先把建单入口修稳，再继续推进发布链路。

涉及文件
- portal_agency/publish_page.py

涉及表
- orders

测试
- python -m py_compile "portal_agency/publish_page.py"

完成定义
- create_order 成功
- 不再出现 company_abbr 缺失 / Row.get / tuple.get / order_code 重复
- orders 中可稳定写入测试单
