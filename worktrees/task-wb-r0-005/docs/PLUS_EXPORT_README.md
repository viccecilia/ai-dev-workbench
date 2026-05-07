# Plus 上传包导出说明

新增能力：
- 根据 analysis_jobs 自动生成可上传到 ChatGPT Plus 的本地批次包
- 自动导出 prompt.txt
- 自动导出 upload_manifest.json
- 自动复制 docs/project_map/*.md
- 自动复制关键 docs 根目录文件

## 生成位置
plus_sync/upload/<批次名>/

## 推荐流程
1. 在 Workbench 里点击“生成 Plus 上传包”
2. 打开 plus_sync/upload/<批次名>/
3. 把里面内容上传给 ChatGPT Plus
4. 拿回 SQL / MD 文件后，放到 plus_sync/inbox/<批次目录>/
5. 回到 Workbench 点击“同步 Plus 回传结果”
