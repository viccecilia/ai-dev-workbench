# ROUND-CODEX-20260507153235

Goal ID: `GOAL-UI-20260507153235`

Goal Name: 创建一个新的 Codex 测试 round。

Execution Mode: `codex`

User task:

```text
创建一个新的 Codex 测试 round。
项目路径：
sandbox_projects/china_charter_landing_v6/
创建文件：
- index.html
- styles.css
- README.md
主题：
国内散客赴日包车咨询落地页 v6
页面要求：
1. 首屏标题：日本包车自由行咨询
2. 三个服务卖点
3. 三条推荐路线
4. 两种车型说明
5. 微信咨询入口
6. FAQ 区域
本轮重点验证：
- 不重复生成 Codex round
- UI_ACTIVE_RUN 是否锁定本轮 round
- Codex output contract 是否通过
- observer 分类是否正常
- scope scanner 是否只检查 task_changed_files
- Gate 是否 accepted
- queue 是否最终 accepted / failed，不停留 running
- 10 节点 stepper 是否显示一致
禁止：
- 不改 ui/
- 不改 tests/
- 不改 scripts/
- 不接服务器
- 不做并发
- 不改 Workbench 自身代码
```

Expected output requested by user/goal:

```text
sandbox_projects/china_charter_landing_v6/index.html
```
