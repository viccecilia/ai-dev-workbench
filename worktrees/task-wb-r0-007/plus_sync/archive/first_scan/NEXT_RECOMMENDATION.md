# NEXT_RECOMMENDATION

只列当前最建议优先改动的 1~3 个局部模块，不给过大的全局方案。

## 1. portal_agency/publish_page.py + portal_agency/publish_orders_bridge.py

当前发布链路仍直接写 orders/order_pool，且文件中存在大量 dynamic fallback / 开发态桥接；最容易造成 orders 与 orders_main 双轨继续扩散。建议先把“发布后的主写库”统一收敛到一条链路。

## 2. repo/dispatch_assignment_repo_fix.py + repo/driver_portal_repo_fix.py

这两处已经形成较明确的‘接单->分配->司机执行’主线，且 fix 版明显比旧版更接近当前表结构。优先继续修这里，能最快打通 carrier 和 driver 实链路。

## 3. repo/locations_repo.py + portal_platform/location_review_page.py

locations 已经是实际公共库，但平台审核页还在按可选字段试探，说明审核闭环未落地。先补 review 字段和审核动作，比重做全局方案更值。
