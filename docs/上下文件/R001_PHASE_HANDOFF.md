\# AI Dev Workbench V4 Slim — R001 Phase Handoff



日期：2026-04-27



\---



\# 一、当前系统定位



我们已经从：



AI Coding Workflow Tool



升级为：



AI CTO Operating System（早期形态）



当前系统架构：



Human

↓

ChatGPT（战略层）

↓

Workbench（调度层）

↓

Codex（执行层）

↓

Verification（裁判层）

↓

Lessons / Archive（长期记忆层）



\---



\# 二、R000（已完成）



完成：



Blueprint

→ Round

→ Task

→ Queue

→ Dispatch

→ Context

→ Result

→ Verification

→ Lessons

→ Archive

→ Autonomous Loop



状态：



8/8 passed



quality score = 100



\---



\# 三、R001-1 External Agent Import MVP（已完成）



实现：



OpenHands

→ scan

→ inbox

→ review

→ reviewed

→ extract

→ active

→ verify



新增文件：



\- init\_external\_agent\_tables.py

\- init\_external\_agent\_memory.py

\- external\_agent\_scanner.py

\- external\_agent\_review\_service.py

\- skill\_extractor\_service.py

\- verify\_external\_agent\_import.py



\---



\# 四、R001-2 Batch External Agent Import（已完成）



从单 agent 升级为批量吸收：



当前吸收：



\- OpenHands

\- SWE-Agent

\- Aider

\- Continue

\- AutoGPT

\- GPT-Pilot



结果：



external\_agent\_sources = 6



external\_agent\_skills(active) = 18



active skill json files = 18



验证：



PASSED



\---



\# 五、R001-3 Skill Tree System（已完成）



新增：



\- migrate\_skill\_tree\_schema.py

\- skill\_tree\_builder\_service.py



数据库新增字段：



\- skill\_tree\_path

\- skill\_level

\- parent\_skill

\- inject\_scope

\- task\_tags

\- priority



生成：



memory/skills/index/



包含：



\- skill\_registry.json

\- skill\_tree.md



当前 skill tree：



architecture/system\_design



planning/task\_decomposition



execution/safe\_patch



execution/minimal\_patch



debugging/traceback\_repair



verification/test\_feedback\_loop



context/context\_pack



context/retrieval



memory/lesson\_memory



review/code\_review



\---



\# 六、R001-4 Runtime Skill Injection（已完成）



新增：



\- skill\_selector\_service.py

\- context\_skill\_injector\_service.py



实现：



task

→ skill match

→ selected\_skills.json

→ CODEX\_CONTEXT\_SKILLS.md

→ inject into CODEX\_CONTEXT.md



测试任务：



Fix Python service import error



成功命中：



\- debugging/traceback\_repair

\- execution/minimal\_patch

\- execution/safe\_patch

\- verification/test\_feedback\_loop

\- context/context\_pack



说明：



Codex 不被硬限制



规则：



优先使用 selected skills



必要时可自行补充工程判断



但必须在 result.json 说明原因



\---



\# 七、当前核心原则（非常重要）



ChatGPT：



战略判断



Workbench：



技能匹配 / 调度 / 记忆 / archive



Codex：



执行层（有限自治）



Verification：



独立裁判



Lessons：



长期能力沉淀



\---



\# 八、当前未完成



R001-5 Capability Review Layer



这是下一窗口唯一任务



\---



\# 九、下一步任务



新增：



\- capability\_review\_service.py

\- CAPABILITY\_REVIEW\_REQUEST.md

\- NEXT\_ROUND\_RECOMMENDATION.md

\- SYSTEM\_CAPABILITY\_MAP.md



目标：



让系统不仅知道：



代码是否成功



还知道：



本轮新增了什么能力



哪些是树干



哪些是树枝



哪些是树叶



下一轮应该做什么



\---



\# 十、明确禁止重复做的内容



不要重复：



\- external agent import

\- batch import

\- skill tree

\- runtime injection



这些已经全部完成

