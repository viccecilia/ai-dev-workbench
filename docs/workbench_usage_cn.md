# Workbench 中文控制台使用说明

## 当前定位

Workbench Control Room 是本地优先的执行治理控制台。它用于查看：

- 当前 Round / Task 进度
- Gate 验收结果
- Verification 验证结果
- ChatGPT / API 判断建议
- Git checkpoint 回退建议
- 部署路线规划

控制台默认只读展示状态。按钮只调用 runner，不直接修改 queue、不绕过 Gate。

## 推荐使用顺序

1. 先看 Dashboard 进度中心，确认当前 Task、Round、Round Group 和蓝图位置。
2. 再看问题处理过程，确认报错、Gate 原因、API 建议和 Workbench 采用动作。
3. 执行前查看 Git 回退节点，必要时复制命令创建本地 checkpoint。
4. 使用执行控制按钮触发下一轮或自动循环。
5. 执行后查看证据面板和结果包，确认验证与 Gate 是否通过。

## 部署路线

### 阶段1：本地运行

优先保证本机上的 queue、runtime、results、verification、Gate 和 Control Room 稳定。

### 阶段2：GitHub/Git 管理版本

使用 Git checkpoint 管理关键节点，后续再接 GitHub 远程 push。

### 阶段3：服务器部署

本地闭环稳定后，再规划服务器目录、权限、日志、守护进程和安全边界。

### 阶段4：微信 / OpenClaw 指挥与回信

微信或 OpenClaw 只作为指挥入口和回信通道，不直接绕过 Workbench Gate。

