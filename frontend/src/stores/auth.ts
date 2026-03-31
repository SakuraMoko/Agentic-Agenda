import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User } from '@/types'
import * as authApi from '@/api/auth'

const TOKEN_KEY = 'agentic_token'
const GUEST_TODOS_KEY = 'agentic_guest_todos'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))

  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isGuest = computed(() => !token.value)

  async function fetchUser() {
    if (!token.value) return
    try {
      user.value = await authApi.getMe()
    } catch {
      logout()
    }
  }

  function setToken(t: string) {
    token.value = t
    localStorage.setItem(TOKEN_KEY, t)
  }

  function logout() {
    user.value = null
    token.value = null
    localStorage.removeItem(TOKEN_KEY)
  }

  // 游客本地存储
  function getGuestTodos() {
    const raw = localStorage.getItem(GUEST_TODOS_KEY)
    return raw ? JSON.parse(raw) : []
  }

  function saveGuestTodos(todos: unknown[]) {
    localStorage.setItem(GUEST_TODOS_KEY, JSON.stringify(todos))
  }

  return { user, token, isLoggedIn, isGuest, fetchUser, setToken, logout, getGuestTodos, saveGuestTodos }
})
