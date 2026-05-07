BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS project_tables (table_id INTEGER PRIMARY KEY AUTOINCREMENT,table_name TEXT NOT NULL UNIQUE,row_count INTEGER,columns_csv TEXT,primary_key_csv TEXT,source_db TEXT,table_summary TEXT,create_sql TEXT);
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('agency_settlement_records',31,'id, oid, agency_company_id, is_paid, paid_at, finance_note, updated_at','id','dispatch.sqlite3','旅行社结算记录','CREATE TABLE agency_settlement_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            oid INTEGER NOT NULL,
            agency_company_id INTEGER NOT NULL,
            is_paid INTEGER DEFAULT 0,
            paid_at TEXT,
            finance_note TEXT,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(oid, agency_company_id)
        )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('auth_tokens',182,'token, user, expires_at','token','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE auth_tokens(
        token TEXT PRIMARY KEY,
        user TEXT NOT NULL,
        expires_at TEXT NOT NULL
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('code_change_logs',0,'log_id, oid, old_code, new_code, change_reason, changed_by, changed_at','log_id','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE code_change_logs
                 (
                     log_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                     oid           INTEGER NOT NULL,
                     old_code      TEXT,
                     new_code      TEXT,
                     change_reason TEXT,
                     changed_by    TEXT,
                     changed_at    TEXT
                 )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('companies',3,'company_id, company_name, company_code, company_type, contact_name, phone, email, status, created_at, company_abbr, address, fax, license_file, review_status','company_id','dispatch.sqlite3','公司资料','CREATE TABLE companies(
        company_id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_name TEXT NOT NULL,
        company_code TEXT,
        company_type TEXT NOT NULL DEFAULT ''carrier'',
        contact_name TEXT,
        phone TEXT,
        email TEXT,
        status TEXT NOT NULL DEFAULT ''active'',
        created_at TEXT
    , company_abbr TEXT, address TEXT, fax TEXT, license_file TEXT, review_status TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('company_daily_sequences',1,'seq_id, company_id, biz_date, seq_type, current_value, updated_at','seq_id','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE company_daily_sequences
                 (
                     seq_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                     company_id    INTEGER NOT NULL,
                     biz_date      TEXT    NOT NULL,
                     seq_type      TEXT    NOT NULL,
                     current_value INTEGER NOT NULL DEFAULT 0,
                     updated_at    TEXT,
                     UNIQUE (company_id, biz_date, seq_type)
                 )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('dispatch_assignments',0,'assign_id, oid, carrier_company_id, driver_id, guide_id, vehicle_key, assigned_by, assigned_at, assignment_status, note','assign_id','dispatch.sqlite3','接单后司机/车辆/导游分配','CREATE TABLE dispatch_assignments
                 (
                     assign_id          INTEGER PRIMARY KEY AUTOINCREMENT,
                     oid                INTEGER NOT NULL,
                     carrier_company_id INTEGER,
                     driver_id          TEXT,
                     guide_id           TEXT,
                     vehicle_key        TEXT,
                     assigned_by        TEXT,
                     assigned_at        TEXT,
                     assignment_status  TEXT DEFAULT ''accepted'',
                     note               TEXT
                 )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('driver_user_bindings',2,'username, driver_name, created_at, updated_at','username','dispatch.sqlite3','司机账号绑定','CREATE TABLE driver_user_bindings (
    username   TEXT PRIMARY KEY,
    driver_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime(''now'')),
    updated_at TEXT NOT NULL DEFAULT (datetime(''now''))
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('drivers',44,'driver_id, name, driver_code, language, status, raw_json, office, license_expiry, license_number, visa_type, visa_expiry, health_check_date, health_valid_days_left, phone, wechat, line, whatsapp, mail, carrier_company_id, user_id','driver_id','dispatch.sqlite3','司机资料','CREATE TABLE drivers(
        driver_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        driver_code TEXT,
        language TEXT,
        status TEXT,
        raw_json TEXT
    , office TEXT, license_expiry TEXT, license_number TEXT, visa_type TEXT, visa_expiry TEXT, health_check_date TEXT, health_valid_days_left REAL, phone TEXT, wechat TEXT, line TEXT, whatsapp TEXT, mail TEXT, carrier_company_id INTEGER, user_id TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('guides',0,'guide_id, carrier_company_id, name, guide_code, guide_abbr, language, language_level, phone, wechat, line, whatsapp, mail, status, raw_json, created_at, updated_at, user_id','guide_id','dispatch.sqlite3','导游资料','CREATE TABLE guides
                 (
                     guide_id           TEXT PRIMARY KEY,
                     carrier_company_id INTEGER,
                     name               TEXT NOT NULL,
                     guide_code         TEXT,
                     guide_abbr         TEXT,
                     language           TEXT,
                     language_level     TEXT,
                     phone              TEXT,
                     wechat             TEXT,
                     line               TEXT,
                     whatsapp           TEXT,
                     mail               TEXT,
                     status             TEXT DEFAULT ''active'',
                     raw_json           TEXT,
                     created_at         TEXT,
                     updated_at         TEXT
                 , user_id TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('locations',27,'std_name, loc_type, aliases','std_name','dispatch.sqlite3','标准地点库；std_name + loc_type + aliases','CREATE TABLE locations(
        std_name TEXT PRIMARY KEY,
        loc_type TEXT,
        aliases TEXT
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_attachments',0,'attach_id, oid, source_type, template_id, file_name, file_path, file_type, visible_to_pool, created_at','attach_id','dispatch.sqlite3','订单附件','CREATE TABLE order_attachments (
    attach_id INTEGER PRIMARY KEY AUTOINCREMENT,
    oid INTEGER NOT NULL,
    source_type TEXT,
    template_id INTEGER,
    file_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_type TEXT,
    visible_to_pool INTEGER DEFAULT 0,
    created_at TEXT
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_execution_events',30,'id, order_id, order_table, event_type, event_label, event_time, operator_user_id, operator_name, lat, lng, note, photo_count, created_at, updated_at, order_kind, status_main, status_sub, operator_user, operator_username','id','dispatch.sqlite3','执行节点事件日志','CREATE TABLE order_execution_events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        order_table TEXT NOT NULL DEFAULT ''orders'',
        event_type TEXT NOT NULL,
        event_label TEXT,
        event_time TEXT NOT NULL,
        operator_user_id TEXT,
        operator_name TEXT,
        lat REAL,
        lng REAL,
        note TEXT,
        photo_count INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    , order_kind TEXT, status_main TEXT, status_sub TEXT, operator_user TEXT, operator_username TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_execution_photos',0,'id, order_id, event_id, order_table, photo_type, file_url, note, uploaded_at, order_kind, file_name, file_path, uploaded_by','id','dispatch.sqlite3','执行节点照片','CREATE TABLE order_execution_photos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        event_id INTEGER,
        order_table TEXT NOT NULL DEFAULT ''orders'',
        photo_type TEXT NOT NULL,
        file_url TEXT NOT NULL,
        note TEXT,
        uploaded_at TEXT NOT NULL
    , order_kind TEXT, file_name TEXT, file_path TEXT, uploaded_by TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_execution_units',0,'unit_id, oid, execution_code, carrier_code, carrier_seq, carrier_company_id, carrier_company_name, vehicle_id, vehicle_key, vehicle_plate_no, vehicle_plate_tail, vehicle_type_code, vehicle_tail_type_code, driver_id, driver_name, driver_code, driver_short_code, driver_display_code, branch_no, branch_code, is_master_branch, service_date, start_time, end_date, end_time, execution_status, progress_node, risk_level, exception_type, current_handler_role, next_action_text, latest_event_time, route_summary, start_loc_std, end_loc_std, route_file_path, attachment_summary, created_at, updated_at, is_deleted','unit_id','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE order_execution_units (
    unit_id INTEGER PRIMARY KEY AUTOINCREMENT,

    oid INTEGER NOT NULL,                        -- 对应 orders.oid

    -- 执行编号
    execution_code TEXT,                        -- 完整执行编号
    carrier_code TEXT,                          -- 车公司代码
    carrier_seq INTEGER,                        -- 车公司接单流水
    carrier_company_id INTEGER,
    carrier_company_name TEXT,

    -- 车辆与司机
    vehicle_id INTEGER,
    vehicle_key TEXT,
    vehicle_plate_no TEXT,
    vehicle_plate_tail TEXT,                    -- 6644
    vehicle_type_code TEXT,                     -- A / H / C / B
    vehicle_tail_type_code TEXT,                -- 6644A

    driver_id INTEGER,
    driver_name TEXT,
    driver_code TEXT,
    driver_short_code TEXT,                     -- CL
    driver_display_code TEXT,                   -- CL / LM

    -- 团单拆分
    branch_no INTEGER DEFAULT 1,                -- 1 / 2 / 3 / 4
    branch_code TEXT,                           -- 01 / 02 / 03
    is_master_branch INTEGER DEFAULT 0,

    -- 执行时间
    service_date TEXT,
    start_time TEXT,
    end_date TEXT,
    end_time TEXT,

    -- 执行状态
    execution_status TEXT,                      -- 待接单 / 已接单 / 已分配司机 / 已到场 / 已接客 / 行程中 / 已完成 / 异常
    progress_node TEXT,                         -- 当前节点
    risk_level TEXT,                            -- normal / attention / urgent
    exception_type TEXT,                        -- 航班延误 / 晚点 / 未接到客人 / 事故中断 / 走散
    current_handler_role TEXT,                  -- carrier / driver / platform / agency
    next_action_text TEXT,                      -- 当前下一步动作
    latest_event_time TEXT,                     -- 最近更新时间

    -- 路线
    route_summary TEXT,
    start_loc_std TEXT,
    end_loc_std TEXT,

    -- 附件
    route_file_path TEXT,
    attachment_summary TEXT,

    created_at TEXT,
    updated_at TEXT,
    is_deleted INTEGER DEFAULT 0
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_fees',0,'fee_id, oid, fee_type, amount_jpy, currency, note, evidence_photo_id, requested_by, requested_at, approved_by, approved_at, paid_at, fee_status','fee_id','dispatch.sqlite3','附加费用','CREATE TABLE order_fees
                 (
                     fee_id            INTEGER PRIMARY KEY AUTOINCREMENT,
                     oid               INTEGER NOT NULL,
                     fee_type          TEXT    NOT NULL,
                     amount_jpy        REAL DEFAULT 0,
                     currency          TEXT DEFAULT ''JPY'',
                     note              TEXT,
                     evidence_photo_id INTEGER,
                     requested_by      TEXT,
                     requested_at      TEXT,
                     approved_by       TEXT,
                     approved_at       TEXT,
                     paid_at           TEXT,
                     fee_status        TEXT DEFAULT ''requested''
                 )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_notes',0,'note_code, note_type','note_code','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE order_notes(
        note_code TEXT PRIMARY KEY,              -- D / X
        note_type TEXT
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_parse_staging',64,'staging_id, source_batch_id, source_line_no, raw_text, order_type_guess, parsed_json, parse_confidence, needs_manual_confirm, manual_confirm_reason, created_at','staging_id','dispatch.sqlite3','解析暂存区','CREATE TABLE order_parse_staging (
    staging_id INTEGER PRIMARY KEY AUTOINCREMENT,

    source_batch_id TEXT,
    source_line_no INTEGER,
    raw_text TEXT NOT NULL,

    order_type_guess TEXT,
    parsed_json TEXT,

    parse_confidence REAL DEFAULT 0,
    needs_manual_confirm INTEGER DEFAULT 0,
    manual_confirm_reason TEXT,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_photos',0,'photo_id, oid, event_id, photo_type, file_name, file_path, uploaded_by, uploaded_at, note','photo_id','dispatch.sqlite3','旧照片表','CREATE TABLE order_photos
                 (
                     photo_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                     oid         INTEGER NOT NULL,
                     event_id    INTEGER,
                     photo_type  TEXT,
                     file_name   TEXT,
                     file_path   TEXT,
                     uploaded_by TEXT,
                     uploaded_at TEXT,
                     note        TEXT
                 )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('order_pool',47,'pool_id, oid, publish_code, agency_company_id, service_date, start_time, service_type, start_loc_std, end_loc_std, seat_count, required_driver_language, required_guide_language, publish_price, currency, pool_status, published_at, expired_at, closed_at, agency_name, remark_text, order_type, start_location_text, end_location_text, pax, bags, vehicle_type_req, vehicle_group_req, language_req, current_price, buy_now_price, heat_score, bid_count, created_at, updated_at, order_id, end_time, status, winner_carrier_id, winner_carrier_name, accepted_price, accepted_at','pool_id','dispatch.sqlite3','交易大厅/市场池','CREATE TABLE order_pool
                 (
                     pool_id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                     oid                      INTEGER NOT NULL,
                     publish_code             TEXT,
                     agency_company_id        INTEGER,
                     service_date             TEXT,
                     start_time               TEXT,
                     service_type             TEXT,
                     start_loc_std            TEXT,
                     end_loc_std              TEXT,
                     seat_count               INTEGER,
                     required_driver_language TEXT,
                     required_guide_language  TEXT,
                     publish_price            REAL,
                     currency                 TEXT,
                     pool_status              TEXT DEFAULT ''open'',
                     published_at             TEXT,
                     expired_at               TEXT,
                     closed_at                TEXT
                 , agency_name TEXT, remark_text TEXT, order_type TEXT, start_location_text TEXT, end_location_text TEXT, pax INTEGER, bags INTEGER, vehicle_type_req TEXT, vehicle_group_req TEXT, language_req TEXT, current_price REAL, buy_now_price REAL, heat_score REAL DEFAULT 0, bid_count INTEGER DEFAULT 0, created_at TEXT, updated_at TEXT, order_id TEXT, end_time TEXT, status TEXT, winner_carrier_id INTEGER, winner_carrier_name TEXT, accepted_price REAL, accepted_at TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('orders',23,'oid, order_code, daily_seq, note_code, raw_text, service_date, start_time, service_type, sub_type, start_loc, end_loc, start_loc_std, end_loc_std, pax, bags, vehicle_type_code, model_hint, color_hint, price_rmb, price_jpy, note_text, driver_id, driver_name, driver_code, driver_language, vehicle_key, vehicle_color, vehicle_snow_tire, parking_jpy, other_cost_jpy, driver_wage_jpy, cost_note, created_at, updated_at, sort_key, end_time, duration_min, extra_json, cost_total_jpy, end_date, calendar_hidden, status_main, status_sub, status, status_updated_at, out_time, in_time, is_deleted, deleted_at, execution_status, execution_time, execution_note, agency_id, carrier_company_id, source_type, visibility_scope, booking_status, settlement_status, assigned_driver_id, assigned_vehicle_id, publish_code, accept_code, dispatch_code, full_order_code, agency_abbr, agency_daily_seq, carrier_abbr, carrier_daily_seq, guide_id, guide_name, publish_price, currency, customer_contact_note, required_driver_note, required_guide_note, service_mmdd, vehicle_plate_suffix, driver_abbr, vehicle_class_code, code_stage, agency_company_id, published_by, published_at, accepted_at, assigned_at, completed_at, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, customer_name, customer_phone, customer_line, customer_wechat, customer_whatsapp, seat_count, charter_hours, needs_manual_confirm, manual_confirm_reason, is_publishable, pool_status, publish_status, start_bid_jpy, buyout_price_jpy, remark_text, attachment_names','oid','dispatch.sqlite3','当前运行中的综合订单表；calendar/portal/hall 多处直接读取','CREATE TABLE orders(
        oid INTEGER PRIMARY KEY AUTOINCREMENT,
        order_code TEXT UNIQUE,

        daily_seq INTEGER NOT NULL DEFAULT 0,
        note_code TEXT,
        raw_text TEXT NOT NULL,

        service_date TEXT,
        start_time TEXT,
        service_type TEXT,
        sub_type TEXT,

        start_loc TEXT,
        end_loc TEXT,
        start_loc_std TEXT,
        end_loc_std TEXT,

        pax INTEGER,
        bags INTEGER,

        vehicle_type_code TEXT,
        model_hint TEXT,
        color_hint TEXT,
        price_rmb REAL,
        price_jpy REAL,
        note_text TEXT,

        driver_id TEXT,
        driver_name TEXT,
        driver_code TEXT,                        -- ✅新增：用于订单号
        driver_language TEXT,

        vehicle_key TEXT,
        vehicle_color TEXT,
        vehicle_snow_tire TEXT,

        parking_jpy REAL,
        other_cost_jpy REAL,
        driver_wage_jpy REAL,
        cost_note TEXT,

        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    , sort_key INTEGER NOT NULL DEFAULT 0, end_time TEXT, duration_min INTEGER, extra_json TEXT, cost_total_jpy REAL, end_date TEXT, calendar_hidden INTEGER DEFAULT 0, status_main TEXT, status_sub TEXT, status TEXT, status_updated_at TEXT, out_time TEXT, in_time TEXT, is_deleted INTEGER DEFAULT 0, deleted_at TEXT, execution_status TEXT, execution_time TEXT, execution_note TEXT, agency_id INTEGER, carrier_company_id INTEGER, source_type TEXT, visibility_scope TEXT, booking_status TEXT, settlement_status TEXT, assigned_driver_id TEXT, assigned_vehicle_id TEXT, publish_code TEXT, accept_code TEXT, dispatch_code TEXT, full_order_code TEXT, agency_abbr TEXT, agency_daily_seq INTEGER DEFAULT 0, carrier_abbr TEXT, carrier_daily_seq INTEGER DEFAULT 0, guide_id TEXT, guide_name TEXT, publish_price REAL, currency TEXT, customer_contact_note TEXT, required_driver_note TEXT, required_guide_note TEXT, service_mmdd TEXT, vehicle_plate_suffix TEXT, driver_abbr TEXT, vehicle_class_code TEXT, code_stage TEXT DEFAULT ''published'', agency_company_id INTEGER, published_by TEXT, published_at TEXT, accepted_at TEXT, assigned_at TEXT, completed_at TEXT, required_driver_language TEXT, required_driver_language_level TEXT, required_guide_language TEXT, required_guide_language_level TEXT, customer_name TEXT, customer_phone TEXT, customer_line TEXT, customer_wechat TEXT, customer_whatsapp TEXT, seat_count INTEGER, charter_hours REAL, needs_manual_confirm INTEGER DEFAULT 0, manual_confirm_reason TEXT, is_publishable INTEGER DEFAULT 0, pool_status TEXT DEFAULT ''not_pooled'', publish_status TEXT, start_bid_jpy REAL, buyout_price_jpy REAL, remark_text TEXT, attachment_names TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('orders_charter_ext',9,'order_id, charter_hours, is_round_trip, route_count, overtime_required, overtime_note, driver_requirement, scenic_area_tags','order_id','dispatch.sqlite3','包车扩展表（v2）','CREATE TABLE orders_charter_ext (
    order_id INTEGER PRIMARY KEY,

    charter_hours REAL,
    is_round_trip INTEGER DEFAULT 0,
    route_count INTEGER DEFAULT 0,

    overtime_required INTEGER DEFAULT 0,
    overtime_note TEXT,

    driver_requirement TEXT,
    scenic_area_tags TEXT,

    FOREIGN KEY(order_id) REFERENCES orders_main(order_id)
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('orders_main',22,'order_id, agency_company_id, source_batch_id, source_line_no, order_type, raw_text, service_date, start_time, from_text, to_text, route_text, route_points_json, guest_name_raw, contact_name, contact_phone, seat_count, vehicle_group, vehicle_type_code, plate_color, vehicle_color, vehicle_hint_text, driver_language, driver_language_level, child_seat_count, price_value, price_currency, price_text, surcharge_text, special_request_text, note_text, parse_confidence, parse_status, needs_manual_confirm, manual_confirm_reason, created_at, updated_at','order_id','dispatch.sqlite3','结构化订单主表（v2）','CREATE TABLE orders_main (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,

    agency_company_id INTEGER,
    source_batch_id TEXT,
    source_line_no INTEGER,

    order_type TEXT NOT NULL,
    raw_text TEXT NOT NULL,

    service_date TEXT,
    start_time TEXT,

    from_text TEXT,
    to_text TEXT,
    route_text TEXT,
    route_points_json TEXT,

    guest_name_raw TEXT,
    contact_name TEXT,
    contact_phone TEXT,

    seat_count INTEGER,
    vehicle_group TEXT,
    vehicle_type_code TEXT,
    plate_color TEXT,
    vehicle_color TEXT,
    vehicle_hint_text TEXT,

    driver_language TEXT,
    driver_language_level TEXT,

    child_seat_count INTEGER DEFAULT 0,

    price_value REAL,
    price_currency TEXT DEFAULT ''JPY'',
    price_text TEXT,
    surcharge_text TEXT,

    special_request_text TEXT,
    note_text TEXT,

    parse_confidence REAL DEFAULT 0,
    parse_status TEXT DEFAULT ''draft'',
    needs_manual_confirm INTEGER DEFAULT 0,
    manual_confirm_reason TEXT,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('orders_transfer_ext',13,'order_id, transfer_kind, airport_code, terminal_hint, flight_no, pickup_place_type, dropoff_place_type, meet_and_greet, late_night_flag','order_id','dispatch.sqlite3','送迎扩展表（v2）','CREATE TABLE orders_transfer_ext (
    order_id INTEGER PRIMARY KEY,

    transfer_kind TEXT,
    airport_code TEXT,
    terminal_hint TEXT,
    flight_no TEXT,

    pickup_place_type TEXT,
    dropoff_place_type TEXT,

    meet_and_greet INTEGER DEFAULT 0,
    late_night_flag INTEGER DEFAULT 0,

    FOREIGN KEY(order_id) REFERENCES orders_main(order_id)
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('publish_jobs',0,'job_id, agency_company_id, job_name, template_id, payload_json, schedule_type, run_at, rrule_text, season_tag, next_run_at, last_run_at, output_mode, job_status, created_by, created_at, updated_at','job_id','dispatch.sqlite3','发布计划/任务','CREATE TABLE publish_jobs (
    job_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agency_company_id INTEGER NOT NULL,
    job_name TEXT NOT NULL,
    template_id INTEGER,
    payload_json TEXT NOT NULL,
    schedule_type TEXT NOT NULL,
    run_at TEXT,
    rrule_text TEXT,
    season_tag TEXT,
    next_run_at TEXT,
    last_run_at TEXT,
    output_mode TEXT DEFAULT ''quick_orders'',
    job_status TEXT DEFAULT ''active'',
    created_by TEXT,
    created_at TEXT,
    updated_at TEXT
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('quick_orders',5,'qid, sort_key, note_code, raw_text, service_date, start_time, service_type, sub_type, start_loc, end_loc, start_loc_std, end_loc_std, pax, bags, vehicle_type_code, model_hint, color_hint, price_rmb, price_jpy, note_text, driver_id, driver_name, driver_code, driver_language, vehicle_key, vehicle_color, vehicle_snow_tire, created_at, updated_at, end_time, duration_min, extra_json, end_date, calendar_hidden, status_main, status_sub, status, status_updated_at, out_time, in_time, agency_company_id, customer_name, customer_phone, customer_line, customer_wechat, customer_whatsapp, seat_count, charter_hours, publish_price, currency, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, needs_manual_confirm, manual_confirm_reason, template_id, route_summary, attachment_count','qid','dispatch.sqlite3','早期快速录单缓冲表','CREATE TABLE quick_orders(
        qid INTEGER PRIMARY KEY AUTOINCREMENT,
        sort_key INTEGER NOT NULL DEFAULT 0,

        note_code TEXT,
        raw_text TEXT NOT NULL,

        service_date TEXT,
        start_time TEXT,
        service_type TEXT,
        sub_type TEXT,

        start_loc TEXT,
        end_loc TEXT,
        start_loc_std TEXT,
        end_loc_std TEXT,

        pax INTEGER,
        bags INTEGER,

        vehicle_type_code TEXT,
        model_hint TEXT,
        color_hint TEXT,
        price_rmb REAL,
        price_jpy REAL,
        note_text TEXT,

        driver_id TEXT,
        driver_name TEXT,
        driver_code TEXT,                        -- ✅新增：用于订单号
        driver_language TEXT,

        vehicle_key TEXT,
        vehicle_color TEXT,
        vehicle_snow_tire TEXT,

        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    , end_time TEXT, duration_min INTEGER, extra_json TEXT, end_date TEXT, calendar_hidden INTEGER DEFAULT 0, status_main TEXT, status_sub TEXT, status TEXT, status_updated_at TEXT, out_time TEXT, in_time TEXT, agency_company_id INTEGER, customer_name TEXT, customer_phone TEXT, customer_line TEXT, customer_wechat TEXT, customer_whatsapp TEXT, seat_count INTEGER, charter_hours REAL, publish_price REAL, currency TEXT, required_driver_language TEXT, required_driver_language_level TEXT, required_guide_language TEXT, required_guide_language_level TEXT, needs_manual_confirm INTEGER DEFAULT 0, manual_confirm_reason TEXT, template_id INTEGER, route_summary TEXT, attachment_count INTEGER DEFAULT 0)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('remark_library',0,'rid, remark_code, remark_label, keyword_patterns, is_active, sort_order, created_at, updated_at','rid','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE remark_library (
    rid INTEGER PRIMARY KEY AUTOINCREMENT,

    remark_code TEXT,               -- SIGN / NIGHT / BABY1 / BABY2 / FLIGHT / HOTEL
    remark_label TEXT,              -- 举牌接机 / 深夜加班 / 婴儿座椅 / 婴儿座椅*2 / 航班号 / 酒店名
    keyword_patterns TEXT,          -- JSON / 文本模式
    is_active INTEGER DEFAULT 1,
    sort_order INTEGER DEFAULT 0,

    created_at TEXT,
    updated_at TEXT
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('route_template_files',0,'file_id, template_id, file_name, file_path, file_type, file_size, parsed_text, created_at','file_id','dispatch.sqlite3','线路模板附件','CREATE TABLE route_template_files (
    file_id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_id INTEGER NOT NULL,
    file_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_type TEXT,
    file_size INTEGER,
    parsed_text TEXT,
    created_at TEXT
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('route_templates',0,'template_id, agency_company_id, template_name, service_type, start_loc_std, end_loc_std, waypoints_json, charter_hours, seat_count, vehicle_type_code, color_hint, required_driver_language, required_driver_language_level, required_guide_language, required_guide_language_level, default_price, currency, customer_name, customer_phone, note_text, season_tag, match_keywords, template_summary, source_order_oid, is_active, created_at, updated_at','template_id','dispatch.sqlite3','旅行社线路模板','CREATE TABLE route_templates (
    template_id INTEGER PRIMARY KEY AUTOINCREMENT,
    agency_company_id INTEGER NOT NULL,
    template_name TEXT NOT NULL,
    service_type TEXT,
    start_loc_std TEXT,
    end_loc_std TEXT,
    waypoints_json TEXT,
    charter_hours REAL,
    seat_count INTEGER,
    vehicle_type_code TEXT,
    color_hint TEXT,
    required_driver_language TEXT,
    required_driver_language_level TEXT,
    required_guide_language TEXT,
    required_guide_language_level TEXT,
    default_price REAL,
    currency TEXT DEFAULT ''JPY'',
    customer_name TEXT,
    customer_phone TEXT,
    note_text TEXT,
    season_tag TEXT,
    match_keywords TEXT,
    template_summary TEXT,
    source_order_oid INTEGER,
    is_active INTEGER DEFAULT 1,
    created_at TEXT,
    updated_at TEXT
)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('user_company_roles',4,'id, username, company_id, role_code, is_default, created_at','id','dispatch.sqlite3','用户-公司角色映射','CREATE TABLE user_company_roles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        company_id INTEGER NOT NULL,
        role_code TEXT NOT NULL,
        is_default INTEGER NOT NULL DEFAULT 1,
        created_at TEXT
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('user_data_scopes',0,'id, username, scope_type, scope_value, created_at','id','dispatch.sqlite3','项目实际存在的数据表','CREATE TABLE user_data_scopes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        scope_type TEXT NOT NULL,   -- all / vehicle_key / driver_name
        scope_value TEXT NOT NULL,
        created_at TEXT NOT NULL
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('users',8,'username, password_hash, role, is_active, created_at, display_name','username','dispatch.sqlite3','用户账号','CREATE TABLE users(
        username TEXT PRIMARY KEY,
        password_hash BLOB NOT NULL,
        role TEXT NOT NULL DEFAULT ''staff'',
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL
    , display_name TEXT)');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('vehicle_locations',0,'id, vehicle_key, lat, lng, speed, heading, accuracy, source, driver_name, order_kind, order_id, status, update_time, created_at, updated_at','id','dispatch.sqlite3','车辆最新位置点','CREATE TABLE vehicle_locations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_key TEXT NOT NULL,
        lat REAL NOT NULL,
        lng REAL NOT NULL,
        speed REAL,
        heading REAL,
        accuracy REAL,
        source TEXT,
        driver_name TEXT,
        order_kind TEXT,
        order_id INTEGER,
        status TEXT,
        update_time TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )');
INSERT OR REPLACE INTO project_tables(table_name,row_count,columns_csv,primary_key_csv,source_db,table_summary,create_sql) VALUES ('vehicles',34,'vehicle_key, plate_text, vehicle_type_code, model_name, color, snow_tire, raw_json, group_name, first_register, arrival_register, inspection_1, inspection_2, shaken_expiry, carrier_company_id','vehicle_key','dispatch.sqlite3','车辆资料','CREATE TABLE vehicles(
        vehicle_key TEXT PRIMARY KEY,
        plate_text TEXT,
        vehicle_type_code TEXT,
        model_name TEXT,
        color TEXT,
        snow_tire TEXT,
        raw_json TEXT
    , group_name TEXT, first_register TEXT, arrival_register TEXT, inspection_1 TEXT, inspection_2 TEXT, shaken_expiry TEXT, carrier_company_id INTEGER)');
COMMIT;