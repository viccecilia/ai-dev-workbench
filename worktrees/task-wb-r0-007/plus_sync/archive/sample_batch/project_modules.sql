DELETE FROM project_modules;

INSERT INTO project_modules(module_code, module_name, module_type, file_path, summary, depends_on, used_tables, used_functions, entry_points, risk_notes)
VALUES
('MOD-001', 'orders_repo', 'repo', 'repo/orders_repo.py', '负责订单主表的基础读写。', 'db.py', 'orders', 'list_orders,get_order,create_order', 'repo/orders_repo.py', '后续需要核对主键口径'),
('MOD-002', 'dispatch_page', 'page', 'portal_carrier/dispatch_page.py', '负责车公司端派车流程入口。', 'orders_repo.py,dispatch_repo.py', 'orders,dispatch_assignments', 'render_dispatch_page', 'portal_carrier/dispatch_page.py', '需与 dispatch_assignments 完全对齐');
