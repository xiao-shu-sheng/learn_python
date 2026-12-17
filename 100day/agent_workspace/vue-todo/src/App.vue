<script setup>
import { computed } from 'vue'
import { useTodos } from './composables/useTodos'
import TodoInput from './components/TodoInput.vue'
import TodoItem from './components/TodoItem.vue'
import TodoFooter from './components/TodoFooter.vue'

const {
  todos,
  filter,
  filteredTodos,
  remainingCount,
  completedCount,
  allDone,
  addTodo,
  removeTodo,
  toggleTodo,
  updateTodo,
  clearCompleted,
  setFilter,
  setAllDone,
} = useTodos()

const emptyText = computed(() => {
  if (todos.value.length === 0) return '还没有任何待办事项，添加第一条吧 ✨'
  if (filter.value === 'active') return '太棒了，所有事情都完成了 🎉'
  if (filter.value === 'completed') return '还没有完成的事项'
  return '这里空空如也'
})

const progress = computed(() => {
  if (todos.value.length === 0) return 0
  return Math.round((completedCount.value / todos.value.length) * 100)
})
</script>

<template>
  <main class="app">
    <header class="app__header">
      <h1 class="app__title">我的待办</h1>
      <p class="app__subtitle">专注当下，一件一件完成。</p>

      <div v-if="todos.length" class="progress" :aria-label="`已完成 ${progress}%`">
        <div class="progress__bar">
          <div class="progress__value" :style="{ width: `${progress}%` }"></div>
        </div>
        <span class="progress__label">{{ progress }}%</span>
      </div>
    </header>

    <section class="card">
      <TodoInput @add="addTodo" />

      <div v-if="todos.length > 1" class="card__toolbar">
        <label class="toggle-all">
          <input
            type="checkbox"
            :checked="allDone"
            @change="setAllDone($event.target.checked)"
          />
          <span>全部标记为{{ allDone ? '未完成' : '已完成' }}</span>
        </label>
      </div>

      <TransitionGroup v-if="filteredTodos.length" name="list" tag="ul" class="todo-list">
        <TodoItem
          v-for="todo in filteredTodos"
          :key="todo.id"
          :todo="todo"
          @toggle="toggleTodo(todo.id)"
          @remove="removeTodo(todo.id)"
          @update="(title) => updateTodo(todo.id, title)"
        />
      </TransitionGroup>
      <p v-else class="empty">{{ emptyText }}</p>

      <TodoFooter
        v-if="todos.length"
        :remaining="remainingCount"
        :completed="completedCount"
        :filter="filter"
        @update:filter="setFilter"
        @clear-completed="clearCompleted"
      />
    </section>

    <p class="app__hint">双击条目可以编辑，数据会自动保存在本地浏览器中。</p>
  </main>
</template>

<style scoped>
.app {
  width: min(640px, 100%);
  padding: 48px 20px 64px;
  margin: 0 auto;
}

.app__header {
  margin-bottom: 22px;
}

.app__title {
  margin: 0;
  font-size: clamp(28px, 6vw, 38px);
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--heading);
}

.app__subtitle {
  margin: 8px 0 0;
  font-size: 14px;
  color: var(--text-soft);
}

.progress {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-top: 18px;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
  color: var(--text-soft);
}

.progress__bar {
  flex: 1;
  height: 6px;
  overflow: hidden;
  background: var(--border);
  border-radius: 999px;
}

.progress__value {
  height: 100%;
  background: linear-gradient(90deg, var(--accent), var(--accent-strong));
  border-radius: inherit;
  transition: width 0.35s ease;
}

.card {
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  box-shadow: var(--shadow);
}

.card__toolbar {
  display: flex;
  justify-content: flex-end;
  padding: 8px 16px;
  border-bottom: 1px solid var(--border);
}

.toggle-all {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  font-size: 13px;
  color: var(--text-soft);
  cursor: pointer;
  user-select: none;
}

.toggle-all input {
  width: 15px;
  height: 15px;
  accent-color: var(--accent);
  cursor: pointer;
}

.todo-list {
  padding: 0;
  margin: 0;
  list-style: none;
}

.empty {
  padding: 44px 20px;
  margin: 0;
  font-size: 14px;
  color: var(--text-faint);
  text-align: center;
}

.app__hint {
  margin: 18px 4px 0;
  font-size: 12px;
  color: var(--text-faint);
  text-align: center;
}

/* 列表增删动画 */
.list-enter-active,
.list-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.list-enter-from {
  opacity: 0;
  transform: translateX(-12px);
}

.list-leave-to {
  opacity: 0;
  transform: translateX(12px);
}

.list-move {
  transition: transform 0.25s ease;
}

@media (max-width: 480px) {
  .app {
    padding: 32px 14px 48px;
  }
}
</style>
