import { defineStore } from 'pinia'
import { ref } from 'vue'
import { chatStream } from '@/api/ai'
import { useTodoStore } from './todo'
import type { ChatMessage } from '@/types'

export const useAiStore = defineStore('ai', () => {
  const messages = ref<ChatMessage[]>([])
  const streaming = ref(false)
  const open = ref(false)

  function toggleChat() {
    open.value = !open.value
  }

  function clearHistory() {
    messages.value = []
  }

  async function sendMessage(text: string) {
    if (!text.trim() || streaming.value) return

    // 添加用户消息
    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: 'user',
      content: text.trim(),
      timestamp: new Date().toISOString(),
    }
    messages.value.push(userMsg)

    // 添加 AI 占位消息（流式填充）
    const aiMsg: ChatMessage = {
      id: `a-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
    }
    messages.value.push(aiMsg)
    streaming.value = true

    // 构建历史（不含最新的 AI 占位）
    const history = messages.value
      .slice(0, -1)
      .filter(m => m.role === 'user' || (m.role === 'assistant' && m.content))
      .map(m => ({ role: m.role, content: m.content }))

    const todoStore = useTodoStore()

    try {
      await chatStream(
        { message: text.trim(), history },
        (chunk) => {
          // 过滤工具调用提示行
          if (chunk.startsWith('[TOOL:')) return
          aiMsg.content += chunk
          // 找到对应消息更新
          const idx = messages.value.findIndex(m => m.id === aiMsg.id)
          if (idx !== -1) messages.value[idx] = { ...aiMsg }
        },
        () => {
          streaming.value = false
          // AI 操作完成后刷新 Todo 列表
          todoStore.fetchTodos()
        },
        (err) => {
          aiMsg.content = `出错了：${err}`
          const idx = messages.value.findIndex(m => m.id === aiMsg.id)
          if (idx !== -1) messages.value[idx] = { ...aiMsg }
          streaming.value = false
        }
      )
    } catch (e) {
      aiMsg.content = '网络错误，请重试'
      streaming.value = false
    }
  }

  return { messages, streaming, open, toggleChat, clearHistory, sendMessage }
})
