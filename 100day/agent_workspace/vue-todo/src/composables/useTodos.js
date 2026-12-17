import { computed, ref, watch } from 'vue'

const STORAGE_KEY = 'vue-todo:items'

/** 兼容不支持 crypto.randomUUID 的环境 */
export function uid() {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID()
  }
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}

function normalize(todo) {
  return {
    id: String(todo.id ?? uid()),
    title: String(todo.title),
    done: Boolean(todo.done),
    createdAt: Number(todo.createdAt) || Date.now(),
  }
}

function loadTodos() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    return parsed.filter((todo) => todo && typeof todo.title === 'string').map(normalize)
  } catch (error) {
    console.warn('[useTodos] 读取本地数据失败：', error)
    return []
  }
}

/**
 * 待办事项的核心状态与操作。
 * 数据会自动同步到 localStorage。
 */
export function useTodos() {
  const todos = ref(loadTodos())
  const filter = ref('all') // all | active | completed

  watch(
    todos,
    (value) => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
      } catch (error) {
        console.warn('[useTodos] 保存本地数据失败：', error)
      }
    },
    { deep: true },
  )

  const filteredTodos = computed(() => {
    if (filter.value === 'active') return todos.value.filter((todo) => !todo.done)
    if (filter.value === 'completed') return todos.value.filter((todo) => todo.done)
    return todos.value
  })

  const remainingCount = computed(() => todos.value.filter((todo) => !todo.done).length)
  const completedCount = computed(() => todos.value.length - remainingCount.value)

  const allDone = computed({
    get: () => todos.value.length > 0 && remainingCount.value === 0,
    set: (value) => {
      todos.value.forEach((todo) => {
        todo.done = Boolean(value)
      })
    },
  })

  function addTodo(title) {
    const text = String(title ?? '').trim()
    if (!text) return false
    todos.value.unshift({ id: uid(), title: text, done: false, createdAt: Date.now() })
    return true
  }

  function removeTodo(id) {
    todos.value = todos.value.filter((todo) => todo.id !== id)
  }

  function toggleTodo(id) {
    const todo = todos.value.find((item) => item.id === id)
    if (todo) todo.done = !todo.done
  }

  /** 更新标题；传入空内容视为删除 */
  function updateTodo(id, title) {
    const todo = todos.value.find((item) => item.id === id)
    if (!todo) return
    const text = String(title ?? '').trim()
    if (!text) {
      removeTodo(id)
      return
    }
    todo.title = text
  }

  function clearCompleted() {
    todos.value = todos.value.filter((todo) => !todo.done)
  }

  /** 一次性把全部待办设为完成 / 未完成 */
  function setAllDone(value) {
    const done = Boolean(value)
    todos.value.forEach((todo) => {
      todo.done = done
    })
  }

  function setFilter(value) {
    if (['all', 'active', 'completed'].includes(value)) filter.value = value
  }

  return {
    // state
    todos,
    filter,
    // derived
    filteredTodos,
    remainingCount,
    completedCount,
    allDone,
    // actions
    addTodo,
    removeTodo,
    toggleTodo,
    updateTodo,
    clearCompleted,
    setFilter,
    setAllDone,
  }
}
