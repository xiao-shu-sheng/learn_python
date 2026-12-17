# Vue Todo

一个使用 **Vue 3 + Vite** 编写的待办事项（Todo）应用，无需任何 UI 框架，纯手写样式，支持浅色 / 深色模式。

## 功能

- ✅ 添加待办事项（空内容自动忽略）
- ✅ 勾选完成 / 取消完成
- ✅ 双击标题进入编辑，`Enter` 保存、`Esc` 取消、失焦自动保存（清空则删除）
- ✅ 删除单条待办
- ✅ 筛选：全部 / 进行中 / 已完成
- ✅ 一键全部标记完成 / 未完成
- ✅ 清除全部已完成
- ✅ 顶部完成进度条 + 剩余数量统计
- ✅ 数据自动持久化到 `localStorage`
- ✅ 列表增删过渡动画、响应式布局、键盘可访问

## 快速开始

```bash
# 安装依赖
npm install

# 启动开发服务器（默认 http://localhost:5173）
npm run dev

# 生产构建
npm run build

# 本地预览构建结果
npm run preview
```

> 需要 Node.js 18+。

## 目录结构

```
vue-todo/
├── index.html
├── package.json
├── vite.config.js
└── src/
    ├── main.js                  # 应用入口
    ├── App.vue                  # 页面布局与状态编排
    ├── assets/
    │   └── main.css             # 全局样式与主题变量
    ├── components/
    │   ├── TodoInput.vue        # 输入框 + 添加按钮
    │   ├── TodoItem.vue         # 单条待办（勾选 / 编辑 / 删除）
    │   └── TodoFooter.vue       # 计数、筛选、清除已完成
    └── composables/
        └── useTodos.js          # 待办状态与 localStorage 持久化
```

## 实现要点

- 使用 `<script setup>` + Composition API，状态逻辑集中在 `useTodos()` 中，组件只负责展示。
- `watch(todos, ..., { deep: true })` + `localStorage` 实现自动保存，`JSON.parse` 失败时安全降级为 `[]`。
- 组件间通过 `defineProps` / `defineEmits` 通信，便于复用与测试。
- `TransitionGroup` 提供列表过渡，`prefers-color-scheme` 自动跟随系统主题。
