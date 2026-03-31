// 用户
export interface User {
  id: number
  username: string
  email: string
  avatar?: string
}

// 项目
export interface Project {
  id: number
  name: string
  color: string
  todo_count?: number
}

// 标签
export interface Tag {
  id: number
  name: string
  color: string
}

// Todo 状态
export type TodoStatus = 'pending' | 'in_progress' | 'done'

// Todo 优先级
export type TodoPriority = 'low' | 'medium' | 'high'

// Todo
export interface Todo {
  id: number
  title: string
  description: string
  status: TodoStatus
  priority: TodoPriority
  due_date: string | null
  project: Project | null
  tags: Tag[]
  created_at: string
  updated_at: string
}

// 创建 Todo
export interface CreateTodoPayload {
  title: string
  description?: string
  priority?: TodoPriority
  due_date?: string
  project?: number
  tags?: number[]
}

// 更新 Todo
export interface UpdateTodoPayload {
  title?: string
  description?: string
  status?: TodoStatus
  priority?: TodoPriority
  due_date?: string | null
  project?: number | null
  tags?: number[]
}

// 筛选参数
export interface TodoFilterParams {
  status?: TodoStatus
  priority?: TodoPriority
  project?: number
  search?: string
  ordering?: string
  due_before?: string
}

// AI 消息
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

// JWT Token 响应
export interface TokenResponse {
  access: string
  refresh: string
}

export interface CaptchaResponse {
  captcha_key: string
  captcha_svg: string
}

export interface SendEmailCodePayload {
  email: string
  captcha_key: string
  captcha_code: string
}

export interface RegisterPayload {
  email: string
  username: string
  password: string
  confirm_password: string
  email_code: string
  captcha_key: string
  captcha_code: string
}
