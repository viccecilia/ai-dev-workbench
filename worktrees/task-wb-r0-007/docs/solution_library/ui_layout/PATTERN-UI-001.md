# PATTERN-UI-001 Streamlit 白底卡片容器标准法

## 基本信息
- pattern_code: PATTERN-UI-001
- pattern_level: standard
- category_l1: ui_layout
- category_l2: card_layout
- project_scope: general

## 问题模式
页面整体发白、透明、层级不清，控件和表格缺少稳定容器。

## 根因
没有统一的页面容器与卡片容器样式，或者父层使用了透明背景/opacity。

## 标准修法
1. 注入全局基础样式；
2. 建立 wb-card 容器；
3. 表格、输入框、按钮统一白底；
4. 禁止父容器透明和低 opacity。

## 方案摘要
统一注入基础 CSS，页面区域采用白底卡片容器承载。

## 适用范围
Streamlit 后台、控制台、管理系统页面。

## 不适用情况
强依赖深色主题或全屏视觉稿时。

## 相关文件
ui/dev_console.py

## 相关表
无

## 标签
streamlit,ui,card,css

## 验证规则
页面主体清晰分区；表格与表单白底可读；无整页透明发虚现象。
