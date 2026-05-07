DELETE FROM project_tables;

INSERT INTO project_tables(table_name, role_summary, key_fields, related_modules, upstream_tables, downstream_tables, current_risks)
VALUES
('orders', '全系统唯一订单事实主表。', 'id,order_code,current_status,settlement_status', 'orders_repo,dispatch_page,driver_task', '', 'order_pool,dispatch_assignments,order_execution_events', '主键口径需统一'),
('dispatch_assignments', '正式派车事实表。', 'id,order_id,driver_id,vehicle_id,assignment_status', 'dispatch_page,driver_task', 'orders', 'driver_task,carrier_calendar', '仍需确认是否所有正式派车都写入');
