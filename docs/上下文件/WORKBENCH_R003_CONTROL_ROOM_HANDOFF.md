# Workbench R003 控制台阶段总结与换窗口交接稿

日期：2026-04-27  
当前阶段：R003-1C 进行中  
主题：从命令行 Workbench 过渡到可视化控制台 + 执行器切换 + Driver UI 真实验证

---

## 一、本窗口的核心结论

这一页对话完成了一个重要转折：

```text
Workbench 不再只是后台脚本系统
而是开始升级为可视化控制中心
```

我们已经从：

```text
ChatGPT 写提示词
用户复制给 Codex
Workbench 手动导入结果
```

推进到：

```text
Workbench 生成下一轮 Prompt
Workbench 选择执行器
Workbench 尝试调用 API
Workbench 查看产物 / 截图 / Review
Workbench 生成发给 ChatGPT 的总结
```

---

## 二、本轮我们做了什么

### 1. Driver UI 真实验证继续推进

我们继续用 DaDa Driver 端作为 Workbench 的真实战场。

已经确认：

```text
driver_demo 账号角色 = driver
force_login 生效
driver 路由已经进入司机端
Driver Mobile Shell 已经修复到可显示内容
```

截图结果显示：

```text
DaDa Driver
Driver workbench
driver_demo
司机执行中心
```

说明：

```text
登录链路 ✅
角色路由 ✅
司机端入口 ✅
主容器渲染 ✅
```

---

### 2. 修复了 Driver Mobile Shell 大问题

之前的问题：

```text
页面顶部大空白
Header 掉到底部
内容没有进入手机壳
页面看起来像被挤出容器
```

通过 TASK-DVR-005A 修复后：

```text
Header 正常进入壳内
主内容正常显示
卡片结构正常
司机执行中心页面可见
```

当前遗留：

```text
底部导航仍未稳定可见
日历页尚未完成视觉验收
```

---

### 3. 定位 Driver Bottom Nav 问题

我们读取了：

```text
portal_driver/main.py
portal_driver/sidebar.py
portal_driver/styles.py
```

结论：

```text
main.py 已经调用 build_driver_bottom_nav_html(selected)
sidebar.py 已经生成 driver-bottom-nav
问题不在 main.py / sidebar.py 是否调用
问题在 styles.py 的布局 / overflow / nav 固定方式
```

当前建议方向：

```text
driver-bottom-nav 应固定在手机壳底部
内容区需要为 bottom nav 预留 padding-bottom
内容区 flex 应限制高度，避免把 nav 推到可视区外
```

---

### 4. Codex 额度用完后的策略调整

当 Codex 额度用完后，我们没有停下，而是确认了系统方向：

```text
Codex 只是执行器之一
Workbench 才是长期操作系统
```

因此决定进入 R003：

```text
Execution Engine Switch
Prompt Evolution Layer
Workbench Control Room
```

也就是让 Workbench 支持：

```text
Manual ChatGPT Plus
Codex
DeepSeek API
OpenAI API
Local Executor
```

---

## 三、R003 已完成的内容

### R003-1A：Next Prompt Generator

新增：

```text
config/execution_engine_config.json
scripts/next_prompt_generator.py
```

能力：

```text
读取上一轮 result / review / visual review
自动生成下一轮 NEXT_PROMPT.md
生成 NEXT_TASK.json
标注推荐执行器
```

验证结果：

```text
NEXT_PROMPT GENERATED
PREV_TASK = TASK-DVR-005A
NEXT_TASK = TASK-DVR-005B
ENGINE = manual_chatgpt_plus
AUTONOMY = prompt_only
```

意义：

```text
Workbench 开始具备 Prompt Evolution Layer
```

---

### R003-1B：Execution Engine Switch

新增：

```text
scripts/execution_engine_switch.py
```

目标：

```text
根据 execution_engine_config.json 选择执行器
```

支持：

```text
manual_chatgpt_plus
codex
openai_api
deepseek_api
local_executor
```

过程中的问题：

一开始即使选择 DeepSeek / OpenAI，仍然显示：

```text
MODE = manual
```

原因：

```text
execution_engine_switch.py 的 run() 逻辑把 API 模式也 fallback 到 manual
```

后续修复方向：

```python
if engine_type in {"api", "openai_compatible_api"}:
    return call_openai_compatible_api(...)
else:
    return manual_execution(...)
```

修复后验证结果：

```text
MODE = api
STATUS = blocked
BLOCKER = Missing environment variable: DEEPSEEK_API_KEY
```

这说明：

```text
API 分支已经打通
现在只差环境变量配置
```

---

### R003-1C：Workbench Control Room

新增：

```text
ui/workbench_control_room.py
docs/rounds/R003/R003_1C_WORKBENCH_CONTROL_ROOM_ZH.md
```

控制台已经具备：

```text
执行器开关
成本模式
自治级别
当前轮次
当前任务
上一任务
下一步目标
一键生成下一轮提示词
一键生成执行器交接文件 / API响应
一键导入目标项目结果
一键运行代码审查
产物查看
Token监控
发给ChatGPT的摘要
```

当前上传的 `workbench_control_room.py` 已经有：

```python
ENGINE_LABELS
COST_LABELS
AUTONOMY_LABELS
artifact_groups()
render_artifact_tree()
render_token_panel()
main()
```

说明控制台骨架已经形成。

---

## 四、我们走过的弯路

### 弯路 1：误以为是浏览器记忆

一开始 Driver 页面总是进入车公司端，以为是：

```text
浏览器缓存
无痕失效
电脑记忆
```

后来发现更准确的问题是：

```text
auth_token 自动登录污染
force_login 没生效
或服务端旧 session / token 没清
```

最后通过：

```text
driver_demo role = driver
force_login 入口
重新启动 Streamlit
```

确认进入司机端。

---

### 弯路 2：以为底部导航没生成

后来检查：

```text
main.py 已经调用 bottom nav
sidebar.py 已经生成 bottom nav html
```

所以不是“没生成”，而是：

```text
CSS 布局 / overflow / flex 高度导致不可见
```

---

### 弯路 3：Codex 把 Workbench 工具写进 DaDa 项目

`ui_visual_observer.py` 一开始被写到了：

```text
planfome/scripts/ui_visual_observer.py
```

但它应该属于：

```text
AI_dev_workbench_v4_slim/scripts/ui_visual_observer.py
```

由此确认了一个新原则：

```text
Workbench 工具必须写在 Workbench 项目
DaDa 产品 UI 才写在 DaDa 项目
```

---

### 弯路 4：API 配置开启但仍然走 manual

原因包括：

```text
openai_api / deepseek_api enabled = false
run() 函数逻辑 fallback 到 manual
环境变量未配置
```

最后确认：

```text
MODE = api
STATUS = blocked
Missing environment variable
```

说明 API 路由已经通，只差 key 环境变量。

---

### 弯路 5：控制台出现 DeltaGenerator

原因是 Streamlit 中有裸调用：

```python
st.container(border=True)
```

正确写法是：

```python
with st.container(border=True):
    ...
```

当前上传的文件里该处已经改成正确写法。

---

## 五、已经确定不做什么

### 1. 不继续让 Codex 长上下文硬跑

Codex 窗口上下文太长会导致：

```text
扫描慢
断线
误扫全仓
误改文件
```

以后每个 Codex 窗口只给：

```text
当前任务
允许扫描范围
禁止修改范围
参考文件
输出路径
```

---

### 2. 不让模型自由发挥

Workbench 的设计原则是：

```text
大模型只做受控执行器
Workbench 负责调度、记忆、边界、验证、归档
```

---

### 3. 不马上开启自动 apply_patch

当前自治级别应保持：

```text
prompt_only
或 suggest_patch
```

暂时不启用：

```text
apply_patch
apply_verify
```

因为 Driver UI 和 DaDa 链路仍然需要人工视觉确认。

---

### 4. 不把 Workbench 工具写进 DaDa 项目

这条已经成为固定原则。

---

## 六、当前项目完成度

### R000：完成

```text
Execution OS
任务能执行
```

### R001：完成

```text
Capability OS
能吸收 agent / skill
能做 skill tree / runtime injection
```

### R002：完成

```text
Organization OS
多代理调度
Codex结果审查
产物标准化
自愈重试
Round close
```

### R002.5：完成雏形

```text
Target Project Importer
UI Visual Observer
真实项目结果导入
自动截图
```

### R003：正在进行

当前已做：

```text
R003-1A Next Prompt Generator ✅
R003-1B Execution Engine Switch 基本打通 ✅
R003-1C Workbench Control Room MVP ✅
```

未完成：

```text
API Key 环境变量配置
控制台美化
执行器 API response 真实验证
Token usage 读取真实 API usage
自动视觉截图按钮化
Bottom nav / Calendar 最终修复
```

---

## 七、当前最重要的下一步

### Step 1：配置 API Key

在启动 Workbench 的 PowerShell 中设置：

```powershell
$env:DEEPSEEK_API_KEY="你的DeepSeek Key"
$env:OPENAI_API_KEY="你的OpenAI Key"
```

或永久设置：

```powershell
setx DEEPSEEK_API_KEY "你的DeepSeek Key"
setx OPENAI_API_KEY "你的OpenAI Key"
```

重新打开 PowerShell 后验证：

```powershell
echo $env:DEEPSEEK_API_KEY
echo $env:OPENAI_API_KEY
```

---

### Step 2：在控制台测试 DeepSeek API

打开：

```powershell
python -m streamlit run ui/workbench_control_room.py
```

选择：

```text
执行器 = DeepSeek API
自治级别 = 建议补丁
```

点击：

```text
生成执行器交接文件 / API响应
```

期待结果：

```text
MODE = api
STATUS = api_response_ready
```

---

### Step 3：继续修 Driver Bottom Nav

当前要做：

```text
TASK-DVR-005B
修复司机端底部导航显示，并验证日历页可以进入
```

已经有 Workbench 自动生成的：

```text
runtime/next_prompt/TASK-DVR-005B/NEXT_PROMPT.md
```

---

## 八、给下一个窗口的直接交接话术

可以直接复制给新窗口：

```text
我们已经完成 Workbench R000/R001/R002，并进入 R003。

当前重点不是继续手敲命令，而是把 Workbench 升级成控制台：

1. R003-1A 已完成：next_prompt_generator.py 可以根据上一轮结果生成 NEXT_PROMPT.md。
2. R003-1B 已完成基本打通：execution_engine_switch.py 已能进入 API 分支，当前阻塞是环境变量 DEEPSEEK_API_KEY / OPENAI_API_KEY 未配置。
3. R003-1C 已完成 MVP：ui/workbench_control_room.py 中文控制台已有执行器开关、任务看板、Artifact Viewer、Token Monitor、一键动作、发给ChatGPT摘要。
4. Driver UI 真实验证中，driver_demo 已能进入司机端，Mobile Shell 已修复，当前遗留问题是底部导航和日历页视觉验收。
5. 当前任务是 TASK-DVR-005B：修复司机端底部导航显示，并验证日历页可以进入。
6. 不要让 Codex 扫全仓，不要改 backend/database/API/login/auth/order lifecycle。只允许改 portal_driver UI / styles / navigation。
7. Workbench 工具必须写在 AI_dev_workbench_v4_slim，不要写进 planfome。
8. 控制台里当前 workbench_control_room.py 已上传，可继续基于它修复和完善。
```

---

## 九、当前一句话总结

```text
R0 = 能执行
R1 = 能学习
R2 = 能组织
R2.5 = 能观察真实项目
R3 = 正在变成可切换执行器的可视化 AI 开发控制台
```

当前方向是正确的。

下一步不是重新设计，而是：

```text
配置 API Key
验证 DeepSeek / OpenAI API
继续 TASK-DVR-005B
把 Driver bottom nav 和 calendar 视觉验收打通
```
