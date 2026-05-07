### TASK-WB-R0-001 统一验证入口与命名

**Priority:** P0
**Status:** pending
**Agent Type:** backend
**Related Files:** scripts/validation_service.py, scripts/verification_service.py, ui/dev_console.py, docs/UPGRADE_NOTES_V4.md
**Tests to Run:** python -m py_compile scripts/verification_service.py
python -m py_compile ui/dev_console.py
**Done Definition:** 只保留一个统一验证服务入口；UI 与调用方统一改为 verification_service；旧 validation_service 停用或转发并给出清晰说明。

## 任务目的
当前存在 `validation_service.py` 与 `verification_service.py` 双命名并存，后续一定会造成调用混乱。

## 具体要求
1. 明确 `verification_service.py` 为唯一正式入口。
2. 处理 `validation_service.py`：
   - 要么删除；
   - 要么保留为兼容转发壳，并在文件头部标记 deprecated。
3. 检查 `ui/dev_console.py`、后续脚本、文档中的引用是否统一。
4. 在 `docs/UPGRADE_NOTES_V4.md` 里记录此次命名统一。

## 验收点
- 不再存在两个并行主入口。
- 验证页和脚本仍可正常调用。
- 说明文档同步更新。
