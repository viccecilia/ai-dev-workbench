### TASK-R2-001 稳定旅行社发布建单入口（缩小版）

**Priority:** P0  
**Related Files:** portal_agency/publish_page.py  
**Related Tables:** orders, company_daily_sequences  
**Tests to Run:** python -m py_compile "portal_agency/publish_page.py"  
**Done Definition:** publish_page.py 完成局部修复，并通过 py_compile；不要求本任务内一次性打通 orders -> order_pool。

#### 目标
只修复 publish_page.py 中与“建单入口稳定性”直接相关的局部问题，避免整文件大改。

#### 本任务只允许处理以下问题
1. `_safe_company_id` 重复定义或冲突
2. 订单号生成在缺失 company 信息时无兜底
3. `company_daily_sequences` 表未创建导致序列号失败
4. 补丁订单号时抛异常导致建单中断

#### 明确限制
- 不要重构整个 publish_page.py
- 不要修改日历区域
- 不要修改 AgGrid 大段 UI
- 不要顺手做 order_pool 同步
- 只做局部、最小修改

#### 成功标志
- `portal_agency/publish_page.py` 能通过 `py_compile`
- 建单入口相关辅助函数更稳
- 没有新的语法错误