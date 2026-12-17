<script setup>
import { nextTick, ref, watch } from 'vue'

const props = defineProps({
  todo: { type: Object, required: true },
})

const emit = defineEmits(['toggle', 'remove', 'update'])

const editing = ref(false)
const draft = ref('')
const inputRef = ref(null)

async function startEdit() {
  draft.value = props.todo.title
  editing.value = true
  await nextTick()
  inputRef.value?.focus()
  inputRef.value?.select()
}

function commit() {
  if (!editing.value) return
  editing.value = false
  const text = draft.value.trim()
  if (text !== props.todo.title) {
    emit('update', text)
  }
}

function cancel() {
  editing.value = false
  draft.value = props.todo.title
}

watch(
  () => props.todo.title,
  (title) => {
    if (!editing.value) draft.value = title
  },
)
</script>

<template>
  <li class="todo-item" :class="{ 'todo-item--done': todo.done, 'todo-item--editing': editing }">
    <label class="todo-item__check">
      <input
        type="checkbox"
        :checked="todo.done"
        :aria-label="`标记「${todo.title}」为${todo.done ? '未完成' : '已完成'}`"
        @change="emit('toggle')"
      />
      <span class="todo-item__box" aria-hidden="true"></span>
    </label>

    <div class="todo-item__body">
      <input
        v-if="editing"
        ref="inputRef"
        v-model="draft"
        class="todo-item__edit"
        type="text"
        aria-label="编辑待办事项"
        @keyup.enter="commit"
        @keyup.esc="cancel"
        @blur="commit"
      />
      <span v-else class="todo-item__title" :title="todo.title" @dblclick="startEdit">
        {{ todo.title }}
      </span>
    </div>

    <button
      v-if="!editing"
      class="todo-item__remove"
      type="button"
      :aria-label="`删除「${todo.title}」`"
      title="删除"
      @click="emit('remove')"
    >
      ×
    </button>
  </li>
</template>

<style scoped>
.todo-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
  transition: background 0.2s;
}

.todo-item:hover {
  background: var(--surface-muted);
}

.todo-item__check {
  display: inline-flex;
  flex: none;
  cursor: pointer;
}

.todo-item__check input {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
}

.todo-item__box {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border: 2px solid var(--border-strong);
  border-radius: 50%;
  transition: all 0.2s;
}

.todo-item__box::after {
  content: '';
  width: 10px;
  height: 6px;
  border-left: 2px solid #fff;
  border-bottom: 2px solid #fff;
  transform: rotate(-45deg) scale(0);
  transition: transform 0.2s;
}

.todo-item__check input:checked + .todo-item__box {
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  border-color: transparent;
}

.todo-item__check input:checked + .todo-item__box::after {
  transform: rotate(-45deg) scale(1);
}

.todo-item__check input:focus-visible + .todo-item__box {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.todo-item__body {
  flex: 1;
  min-width: 0;
}

.todo-item__title {
  display: block;
  overflow: hidden;
  color: var(--text);
  line-height: 1.5;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: text;
  transition: color 0.2s;
}

.todo-item--done .todo-item__title {
  color: var(--text-faint);
  text-decoration: line-through;
}

.todo-item__edit {
  width: 100%;
  padding: 4px 8px;
  font: inherit;
  color: var(--text);
  background: var(--surface);
  border: 1px solid var(--accent);
  border-radius: 8px;
  outline: none;
}

.todo-item__remove {
  flex: none;
  width: 28px;
  height: 28px;
  font-size: 20px;
  line-height: 1;
  color: var(--text-faint);
  background: transparent;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s, color 0.2s, background 0.2s;
}

.todo-item:hover .todo-item__remove,
.todo-item__remove:focus-visible {
  opacity: 1;
}

.todo-item__remove:hover {
  color: #e5484d;
  background: rgba(229, 72, 77, 0.1);
}

@media (hover: none) {
  .todo-item__remove {
    opacity: 1;
  }
}
</style>
