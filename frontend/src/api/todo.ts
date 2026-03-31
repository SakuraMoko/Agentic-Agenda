import request from './request'
import type { Todo, CreateTodoPayload, UpdateTodoPayload, TodoFilterParams } from '@/types'

function normalizeList<T>(data: any): T[] {
  if (Array.isArray(data)) return data as T[]
  if (Array.isArray(data?.results)) return data.results as T[]
  return []
}

export async function getTodos(params?: TodoFilterParams): Promise<Todo[]> {
  const data = await request.get('/todos/', { params })
  return normalizeList<Todo>(data)
}

export function getTodoById(id: number): Promise<Todo> {
  return request.get(`/todos/${id}/`)
}

export function createTodo(payload: CreateTodoPayload): Promise<Todo> {
  return request.post('/todos/', payload)
}

export function updateTodo(id: number, payload: UpdateTodoPayload): Promise<Todo> {
  return request.patch(`/todos/${id}/`, payload)
}

export function deleteTodo(id: number): Promise<void> {
  return request.delete(`/todos/${id}/`)
}
