<script setup>
defineProps({
  remaining: { type: Number, required: true },
  completed: { type: Number, required: true },
  filter: { type: String, required: true },
})

const emit = defineEmits(['update:filter', 'clear-completed'])

const filters = [
  { value: 'all', label: '全部' },
  { value: 'active', label: '进行中' },
  { value: 'completed', label: '已完成' },
]
</script>

<template>
  <footer class="todo-footer">
    <span class="todo-footer__count">
      剩余 <strong>{{ remaining }}</strong> 项
    </span>

    <div class="todo-footer__filters" role="group" aria-label="筛选待办事项">
      <button
        v-for="item in filters"
        :key="item.value"
        class="todo-footer__filter"
        :class="{ 'is-active': filter === item.value }"
        type="button"
        :aria-pressed="filter === item.value"
        @click="emit('update:filter', item.value)"
      >
        {{ item.label }}
      </button>
    </div>

    <button
      v-if="completed > 0"
      class="todo-footer__clear"
      type="button"
      @click="emit('clear-completed')"
    >
      清除已完成
    </button>
    <span v-else class="todo-footer__spacer" aria-hidden="true"></span>
  </footer>
</template>

<style scoped>
.todo-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  font-size: 13px;
  color: var(--text-soft);
}

.todo-footer__count strong {
  color: var(--text);
}

.todo-footer__filters {
  display: flex;
  gap: 4px;
  padding: 3px;
  background: var(--surface-muted);
  border-radius: 10px;
}

.todo-footer__filter {
  padding: 5px 12px;
  font: inherit;
  font-size: 13px;
  color: var(--text-soft);
  background: transparent;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: color 0.2s, background 0.2s, box-shadow 0.2s;
}

.todo-footer__filter:hover {
  color: var(--text);
}

.todo-footer__filter.is-active {
  color: var(--accent-strong);
  background: var(--surface);
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.12);
}

.todo-footer__clear {
  padding: 5px 10px;
  font: inherit;
  font-size: 13px;
  color: var(--text-soft);
  background: transparent;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: color 0.2s, background 0.2s;
}

.todo-footer__clear:hover {
  color: #e5484d;
  background: rgba(229, 72, 77, 0.1);
}

.todo-footer__spacer {
  width: 0;
}
</style>
