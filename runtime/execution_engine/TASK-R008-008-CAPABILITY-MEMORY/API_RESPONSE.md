我来看一下当前的文件结构，只关注需要修改的两个文件。

## 分析文件

### runtime/capability/capability_memory.py

从错误消息看，这个文件很可能还不存在，需要创建。让我先检查是否存在。

### replan_engine.py

这个文件可能存在也可能不存在。需要根据指令来处理。

## 执行

让我首先检查文件是否存在：

<execute_command>
<command>ls -la runtime/capability/capability_memory.py replan_engine.py 2>&1 || echo "FILES_MISSING"</command>
</execute_command>