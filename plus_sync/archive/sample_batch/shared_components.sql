DELETE FROM shared_components;

INSERT INTO shared_components(component_code, component_name, component_type, summary, owner_module, used_by_modules, input_contract, output_contract, do_not_duplicate, reuse_rules, migration_notes)
VALUES
('SHARED-LOC-001', 'locations', 'shared_data_library', '全局地点识别与标准化组件。', 'core/location_library.py', 'agency_publish,parser,dispatch_calendar', '原始地点文本、机场代码、地址片段', '标准地点对象或地点主键', 1, '凡涉及地点输入、展示、匹配，必须优先调用此组件，禁止平行复制地点库。', '未知地点先落待审池，后续由平台端审批入库');
