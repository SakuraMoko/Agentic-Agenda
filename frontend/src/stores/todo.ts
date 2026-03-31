import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Todo, CreateTodoPayload, UpdateTodoPayload, TodoFilterParams, TodoPriority } from '@/types'
import * as todoApi from '@/api/todo'
import { ElMessage } from 'element-plus'
import { useAuthStore } from './auth'

function priorityRank(p: TodoPriority) {
  if (p === 'high') return 3
  if (p === 'medium') return 2
  return 1
}

function applyGuestFilters(list: Todo[], params?: TodoFilterParams): Todo[] {
  if (!params) return [...list]

  let result = [...list]

  if (params.status) result = result.filter(t => t.status === params.status)
  if (params.priority) result = result.filter(t => t.priority === params.priority)
  if (params.project) result = result.filter(t => t.project?.id === params.project)
  if (params.search?.trim()) {
    const q = params.search.trim().toLowerCase()
    result = result.filter(t =>
      t.title.toLowerCase().includes(q) || t.description.toLowerCase().includes(q)
    )
  }
  if (params.due_before) {
    result = result.filter(t => !!t.due_date && t.due_date <= params.due_before!)
  }

  const ordering = params.ordering ?? '-created_at'
  result.sort((a, b) => {
    if (ordering === 'created_at') return a.created_at.localeCompare(b.created_at)
    if (ordering === '-created_at') return b.created_at.localeCompare(a.created_at)
    if (ordering === 'due_date') return (a.due_date ?? '9999-12-31').localeCompare(b.due_date ?? '9999-12-31')
    if (ordering === '-priority') return priorityRank(b.priority) - priorityRank(a.priority)
    return 0
  })

  return result
}

export const useTodoStore = defineStore('todo', () => {
  const todos = ref<Todo[]>([])
  const loading = ref(false)

  const pendingTodos = computed(() => todos.value.filter(t => t.status === 'pending'))
  const doneTodos = computed(() => todos.value.filter(t => t.status === 'done'))

  function saveGuest(t: Todo[]) {
    const authStore = useAuthStore()
    authStore.saveGuestTodos(t)
  }

  function loadGuest(): Todo[] {
    const authStore = useAuthStore()
    const raw = authStore.getGuestTodos()
    return Array.isArray(raw) ? raw as Todo[] : []
  }

  async function fetchTodos(params?: TodoFilterParams) {
    const authStore = useAuthStore()
    loading.value = true
    try {
      if (authStore.isGuest) {
        const localTodos = loadGuest()
        todos.value = applyGuestFilters(localTodos, params)
        return
      }

      const data = await todoApi.getTodos(params)
      todos.value = data
    } finally {
      loading.value = false
    }
  }

  async function addTodo(payload: CreateTodoPayload) {
    const authStore = useAuthStore()

    if (authStore.isGuest) {
      const created: Todo = {
        id: Date.now(),
        title: payload.title,
        description: payload.description ?? '',
        status: 'pending',
        priority: payload.priority ?? 'medium',
        due_date: payload.due_date ?? null,
        project: null,
        tags: [],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
      const local = loadGuest()
      const next = [created, ...local]
      saveGuest(next)
      todos.value = next
      return
    }

    const tempId = Date.now()
    const optimistic: Todo = {
      id: tempId,
      title: payload.title,
      description: payload.description ?? '',
      status: 'pending',
      priority: payload.priority ?? 'medium',
      due_date: payload.due_date ?? null,
      project: null,
      tags: [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    }
    todos.value.unshift(optimistic)

    try {
      const created = await todoApi.createTodo(payload)
      const idx = todos.value.findIndex(t => t.id === tempId)
      if (idx !== -1) todos.value[idx] = created
    } catch {
      todos.value = todos.value.filter(t => t.id !== tempId)
      ElMessage.error('创建失败，请重试')
    }
  }

  async function editTodo(id: number, payload: UpdateTodoPayload) {
    const authStore = useAuthStore()
    const idx = todos.value.findIndex(t => t.id === id)
    if (idx === -1) return

    if (authStore.isGuest) {
      const next = [...todos.value]
      next[idx] = {
        ...next[idx],
        ...(payload.title !== undefined ? { title: payload.title } : {}),
        ...(payload.description !== undefined ? { description: payload.description } : {}),
        ...(payload.status !== undefined ? { status: payload.status } : {}),
        ...(payload.priority !== undefined ? { priority: payload.priority } : {}),
        ...(payload.due_date !== undefined ? { due_date: payload.due_date } : {}),
        updated_at: new Date().toISOString(),
      }
      todos.value = next
      saveGuest(next)
      return
    }

    const backup = { ...todos.value[idx] }
    todos.value[idx] = {
      ...todos.value[idx],
      ...(payload.title !== undefined ? { title: payload.title } : {}),
      ...(payload.description !== undefined ? { description: payload.description } : {}),
      ...(payload.status !== undefined ? { status: payload.status } : {}),
      ...(payload.priority !== undefined ? { priority: payload.priority } : {}),
      ...(payload.due_date !== undefined ? { due_date: payload.due_date } : {}),
    }

    try {
      const updated = await todoApi.updateTodo(id, payload)
      todos.value[idx] = updated
    } catch {
      todos.value[idx] = backup
      ElMessage.error('更新失败，请重试')
    }
  }

  async function removeTodo(id: number) {
    const authStore = useAuthStore()
    const idx = todos.value.findIndex(t => t.id === id)
    if (idx === -1) return

    if (authStore.isGuest) {
      const next = todos.value.filter(t => t.id !== id)
      todos.value = next
      saveGuest(next)
      return
    }

    const backup = todos.value[idx]
    todos.value.splice(idx, 1)
    try {
      await todoApi.deleteTodo(id)
    } catch {
      todos.value.splice(idx, 0, backup)
      ElMessage.error('删除失败，请重试')
    }
  }

  async function toggleTodo(id: number) {
    const todo = todos.value.find(t => t.id === id)
    if (!todo) return
    const newStatus = todo.status === 'done' ? 'pending' : 'done'
    await editTodo(id, { status: newStatus })
  }

  return { todos, loading, pendingTodos, doneTodos, fetchTodos, addTodo, editTodo, removeTodo, toggleTodo }
})
