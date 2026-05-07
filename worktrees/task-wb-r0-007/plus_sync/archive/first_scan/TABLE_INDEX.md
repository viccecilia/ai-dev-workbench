# TABLE_INDEX

以下表名全部来自 `dispatch.sqlite3` 的真实 `sqlite_master`。

## agency_settlement_records

- 行数：31
- 主键：id
- 字段：id, oid, agency_company_id, is_paid, paid_at, finance_note, updated_at
- 说明：旅行社结算记录

## auth_tokens

- 行数：182
- 主键：token
- 字段：token, user, expires_at
- 说明：项目实际存在的数据表

## code_change_logs

- 行数：0
- 主键：log_id
- 字段：log_id, oid, old_code, new_code, change_reason, changed_by, changed_at
- 说明：项目实际存在的数据表

## companies

- 行数：3
- 主键：company_id
- 字段：company_id, company_name, company_code, company_type, contact_name, phone, email, status, created_at, company_abbr, address, fax, license_file, review_status
- 说明：公司资料

## company_daily_sequences

- 行数：1
- 主键：seq_id
- 字段：seq_id, company_id, biz_date, seq_type, current_value, updated_at
- 说明：项目实际存在的数据表

## dispatch_assignments

- 行数：0
- 主键：assign_id
- 字段：assign_id, oid, carrier_company_id, driver_id, guide_id, vehicle_key, assigned_by, assigned_at, assignment_status, note
- 说明：接单后司机/车辆/导游分配

## driver_user_bindings

- 行数：2
- 主键：username
- 字段：username, driver_name, created_at, updated_at
- 说明：司机账号绑定

## drivers

- 行数：44
- 主键：driver_id
- 字段：driver_id, name, driver_code, language, status, raw_json, office, license_expiry, license_number, visa_type, visa_expiry, health_check_date, health_valid_days_left, phone, wechat, line, whatsapp, mail, carrier_company_id, user_id
- 说明：司机资料

## guides

- 行数：0
- 主键：guide_id
- 字段：guide_id, carrier_company_id, name, guide_code, guide_abbr, language, language_level, phone, wechat, line, whatsapp, mail, status, raw_json, created_at, updated_at, user_id
- 说明：导游资料

## locations

- 行数：27
- 主键：std_name
- 字段：std_name, loc_type, aliases
- 说明：标准地点库；std_name + loc_type + aliases

## order_attachments

- 行数：0
- 主键：attach_id
- 字段：attach_id, oid, source_type, template_id, file_name, file_path, file_type, visible_to_pool, created_at
- 说明：订单附件

## order_execution_events

- 行数：30
- 主键：id
- 字段：id, order_id, order_table, event_type, event_label, event_time, operator_user_id, operator_name, lat, lng, note, photo_count, created_at, updated_at, order_kind, status_main, status_sub, operator_user, operator_username
- 说明：执行节点事件日志

## order_execution_photos

- 行数：0
- 主键：id
- 字段：id, order_id, event_id, order_table, photo_type, file_url, note, uploaded_at, order_kind, file_name, file_path, uploaded_by
- 说明：执行节点照片

## order_execution_units

- 行数：0
- 主键：unit_id
- 字段：unit_id, oid, execution_code, carrier_code, carrier_seq, carrier_company_id, carrier_company_name, vehicle_id, vehicle_key, vehicle_plate_no, vehicle_plate_tail, vehicle_type_code, vehicle_tail_type_code, driver_id, driver_name, driver_code, driver_short_code, driver_display_code, branch_no, branch_code, is_master_branch, service_date, start_time, end_date, end_time, execution_status, progress_node, risk_level, exception_type, current_handler_role, next_action_text, latest_event_time, route_summary, start_loc_std, end_loc_std, route_file_path, attachment_summary, created_at, updated_at, is_deleted
- 说明：项目实际存在的数据表

## order_fees

- 行数：0
- 主键：fee_id
- 字段：fee_id, oid, fee_type, amount_jpy, currency, note, evidence_photo_id, requested_by, requested_at, approved_by, approved_at, paid_at, fee_status
- 说明：附加费用

## order_notes

- 行数：0
- 主键：note_code
- 字段：note_code, note_type
- 说明：项目实际存在的数据表

## order_parse_staging

- 行数：64
- 主键：staging_id
- 字段：staging_id, source_batch_id, source_line_no, raw_text, order_type_guess, parsed_json, parse_confidence, needs_manual_confirm, manual_confirm_reason, created_at
- 说明：解析暂存区

## order_photos

- 行数：0
- 主键：photo_id
- 字段：photo_id, oid, event_id, photo_type, file_name, file_path, uploaded_by, uploaded_at, note
- 说明：旧照片表

## order_pool

- 行数：47
- 主键：pool_id
- 字段：pool_id, oid, publish_code, agency_company_id, service_date, start_time, service_type, start_loc_std, end_loc_std, seat_count, required_driver_language, required_guide_language, publish_price, currency, pool_status, published_at, expired_at, closed_at, agency_name, remark_text, order_type, start_location_text, end_location_text, pax, bags, vehicle_type_req, vehicle_group_req, language_req, current_price, buy_now_price, heat_score, bid_count, created_at, updated_at, order_id, end_time, status, winner_carrier_id, winner_carrier_name, accepted_price, accepted_at
- 说明：交易大厅/市场池

## orders

- 行数：23
- 主键：oid
- 字段：oid, order_code, daily_seq, note_code, raw_text, service_date, start_time, service_type, sub_type, start_loc, end_loc, start_loc_std, end_loc_std, pax, bags, vehicle_type_code, model_hint, color_hint, price_rmb, price_jpy, note_text, driver_id, driver_name, driver_code, driver_language, vehicle_key, vehicle_color, vehicle_snow_tire, parking_jpy, other_cost_jpy, driver_wage_jpy, cost_note, created_at, updated_at, sort_key, end_time, duration_min, extra_json, cost_total_jpy, end_date, calendar_hidden, status_main, status_sub, status, status_updated_at, out_time, in_time, is_deleted, deleted_at, execution_status, execution_time, execution_note, agency_id, carrier_company_id, source_type, visibility_scope, booking_status, settlement_status, assigned_driver_id, assigned_vehicle_id, publish_code, accept_code, dispatch_code, full_order_code, agency_abbr, agency_daily_seq, carrier_abbr, carrier_daily_seq, guide_id, guide_name, publish_price, currency, customer_contact_note, required_driver_note, required_guide_note, service_mmdd, vehicle_plate_suffix, driver_abbr, vehicle_class_code, code_stage, agency_company_id, published_by, published_at, accepted_at, assigned_at, completed_at, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, customer_name, customer_phone, customer_line, customer_wechat, customer_whatsapp, seat_count, charter_hours, needs_manual_confirm, manual_confirm_reason, is_publishable, pool_status, publish_status, start_bid_jpy, buyout_price_jpy, remark_text, attachment_names
- 说明：当前运行中的综合订单表；calendar/portal/hall 多处直接读取

## orders_charter_ext

- 行数：9
- 主键：order_id
- 字段：order_id, charter_hours, is_round_trip, route_count, overtime_required, overtime_note, driver_requirement, scenic_area_tags
- 说明：包车扩展表（v2）

## orders_main

- 行数：22
- 主键：order_id
- 字段：order_id, agency_company_id, source_batch_id, source_line_no, order_type, raw_text, service_date, start_time, from_text, to_text, route_text, route_points_json, guest_name_raw, contact_name, contact_phone, seat_count, vehicle_group, vehicle_type_code, plate_color, vehicle_color, vehicle_hint_text, driver_language, driver_language_level, child_seat_count, price_value, price_currency, price_text, surcharge_text, special_request_text, note_text, parse_confidence, parse_status, needs_manual_confirm, manual_confirm_reason, created_at, updated_at
- 说明：结构化订单主表（v2）

## orders_transfer_ext

- 行数：13
- 主键：order_id
- 字段：order_id, transfer_kind, airport_code, terminal_hint, flight_no, pickup_place_type, dropoff_place_type, meet_and_greet, late_night_flag
- 说明：送迎扩展表（v2）

## publish_jobs

- 行数：0
- 主键：job_id
- 字段：job_id, agency_company_id, job_name, template_id, payload_json, schedule_type, run_at, rrule_text, season_tag, next_run_at, last_run_at, output_mode, job_status, created_by, created_at, updated_at
- 说明：发布计划/任务

## quick_orders

- 行数：5
- 主键：qid
- 字段：qid, sort_key, note_code, raw_text, service_date, start_time, service_type, sub_type, start_loc, end_loc, start_loc_std, end_loc_std, pax, bags, vehicle_type_code, model_hint, color_hint, price_rmb, price_jpy, note_text, driver_id, driver_name, driver_code, driver_language, vehicle_key, vehicle_color, vehicle_snow_tire, created_at, updated_at, end_time, duration_min, extra_json, end_date, calendar_hidden, status_main, status_sub, status, status_updated_at, out_time, in_time, agency_company_id, customer_name, customer_phone, customer_line, customer_wechat, customer_whatsapp, seat_count, charter_hours, publish_price, currency, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, needs_manual_confirm, manual_confirm_reason, template_id, route_summary, attachment_count
- 说明：早期快速录单缓冲表

## remark_library

- 行数：0
- 主键：rid
- 字段：rid, remark_code, remark_label, keyword_patterns, is_active, sort_order, created_at, updated_at
- 说明：项目实际存在的数据表

## route_template_files

- 行数：0
- 主键：file_id
- 字段：file_id, template_id, file_name, file_path, file_type, file_size, parsed_text, created_at
- 说明：线路模板附件

## route_templates

- 行数：0
- 主键：template_id
- 字段：template_id, agency_company_id, template_name, service_type, start_loc_std, end_loc_std, waypoints_json, charter_hours, seat_count, vehicle_type_code, color_hint, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, default_price, currency, customer_name, customer_phone, note_text, season_tag, match_keywords, template_summary, source_order_oid, is_active, created_at, updated_at
- 说明：旅行社线路模板

## user_company_roles

- 行数：4
- 主键：id
- 字段：id, username, company_id, role_code, is_default, created_at
- 说明：用户-公司角色映射

## user_data_scopes

- 行数：0
- 主键：id
- 字段：id, username, scope_type, scope_value, created_at
- 说明：项目实际存在的数据表

## users

- 行数：8
- 主键：username
- 字段：username, password_hash, role, is_active, created_at, display_name
- 说明：用户账号

## vehicle_locations

- 行数：0
- 主键：id
- 字段：id, vehicle_key, lat, lng, speed, heading, accuracy, source, driver_name, order_kind, order_id, status, update_time, created_at, updated_at
- 说明：车辆最新位置点

## vehicles

- 行数：34
- 主键：vehicle_key
- 字段：vehicle_key, plate_text, vehicle_type_code, model_name, color, snow_tire, raw_json, group_name, first_register, arrival_register, inspection_1, inspection_2, shaken_expiry, carrier_company_id
- 说明：车辆资料
