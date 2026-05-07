I’ll patch only `scripts/ui_visual_observer.py` for the new `carrier` mode and avoid touching business/UI/database code.
无法直接修改文件：当前环境没有提供文件系统/执行工具，我不能安全读取或 patch `scripts/ui_visual_observer.py`。

同时，当前治理约束存在冲突：

- `TEMP_RULES` 指定：**Active Patch: R006-005 Governance Injection**
- 并要求：**Only patch prompt injection**
- 但当前任务要求修改：`scripts/ui_visual_observer.py`

这不属于 prompt injection patch。按治理规则，我不能在该轮次直接修改该文件。

如需继续，请切换/更新当前 Active Patch，允许修改：

```text
scripts/ui_visual_observer.py
```

并明确本轮允许：

```text
- Patch visual observer automation
- Add mode=carrier
```

然后我可以基于该文件内容提供最小补丁，完成：

- `mode=carrier`
- 自动登录车公司端
- 依次截图 11 个页面
- 输出到 `runtime/screenshots/ROUND-DADA-FLEET-UI-001/`
- 生成 `runtime/visual_review/ROUND-DADA-FLEET-UI-001/VISUAL_REVIEW.md`
- 记录页面打开、空白页、HTML 裸露、布局挤压、截图成功状态

请提供 `scripts/ui_visual_observer.py` 当前内容，或放开文件访问后我再继续。