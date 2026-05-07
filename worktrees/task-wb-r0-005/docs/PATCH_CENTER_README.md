# PATCH CENTER 使用说明

这是 AI IDE 第二批核心能力。

## 能力
- 生成 patch 提示词
- 接收 ChatGPT 返回的 patch JSON
- 预览 unified diff
- 应用 patch
- 语法验证
- 回滚 patch

## 推荐流程
1. 先在控制台确认“当前最建议修改”
2. 选一个目标文件
3. 点击“生成 Patch 提示词”
4. 把提示词发送给 ChatGPT
5. 把返回的 JSON 粘贴回来
6. 先预览 diff
7. 再应用 patch
8. 语法验证
9. 如有问题，立即回滚

## 当前支持
- replace_file：整文件替换

后续可以增加：
- replace_function
- insert_block
- delete_block
