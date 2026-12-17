<script setup>
import { ref } from 'vue'

const emit = defineEmits(['add'])
const draft = ref('')

function submit() {
  if (emit('add', draft.value) !== false) {
    draft.value = ''
  }
}
</script>

<template>
  <form class="todo-input" @submit.prevent="submit">
    <input
      v-model="draft"
      class="todo-input__field"
      type="text"
      placeholder="接下来要做什么？"
      aria-label="新的待办事项"
      autofocus
    />
    <button class="todo-input__submit" type="submit" :disabled="!draft.trim()">
      添加
    </button>
  </form>
</template>

<style scoped>
.todo-input {
  display: flex;
  gap: 10px;
  padding: 16px;
  border-bottom: 1px solid var(--border);
}

.todo-input__field {
  flex: 1;
  min-width: 0;
  padding: 12px 14px;
  font: inherit;
  color: var(--text);
  background: var(--surface-muted);
  border: 1px solid transparent;
  border-radius: 12px;
  outline: none;
  transition: border-color 0.2s, background 0.2s;
}

.todo-input__field::placeholder {
  color: var(--text-faint);
}

.todo-input__field:focus {
  background: var(--surface);
  border-color: var(--accent);
}

.todo-input__submit {
  flex: none;
  padding: 0 20px;
  font: inherit;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: transform 0.15s, opacity 0.2s, box-shadow 0.2s;
}

.todo-input__submit:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px -6px var(--accent);
}

.todo-input__submit:active:not(:disabled) {
  transform: translateY(0);
}

.todo-input__submit:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
</style>
