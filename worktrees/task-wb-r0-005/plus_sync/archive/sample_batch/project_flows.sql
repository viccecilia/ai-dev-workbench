DELETE FROM project_flows;

INSERT INTO project_flows(flow_code, flow_name, start_module, steps_summary, related_tables, related_pages, current_status, known_gaps)
VALUES
('FLOW-001', '订单主链路', 'agency_publish_page', '创建订单 -> 发布 -> 接单 -> 派车 -> 司机执行 -> 完成 -> 结算', 'orders,order_pool,dispatch_assignments,order_execution_events', '旅行社发布页,订单大厅,调度中心,司机任务页', 'partial', 'dispatch_assignments 与 current_status 仍需收口');
