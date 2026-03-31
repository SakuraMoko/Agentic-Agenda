import request from './request'
import type { ChatMessage } from '@/types'

export interface ChatPayload {
  message: string
  history: { role: 'user' | 'assistant'; content: string }[]
}

/**
 * 发送 AI 消息，返回 SSE 流式 EventSource 风格的 ReadableStream
 * 通过 fetch + ReadableStream 处理 SSE
 */
export async function chatStream(
  payload: ChatPayload,
  onChunk: (content: string) => void,
  onDone: () => void,
  onError: (err: string) => void
): Promise<void> {
  const token = localStorage.getItem('agentic_token')
  const response = await fetch('/api/ai/chat/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    onError(`请求失败: ${response.status}`)
    return
  }

  const reader = response.body?.getReader()
  if (!reader) { onError('无法读取响应流'); return }

  const decoder = new TextDecoder('utf-8')
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''

    for (const line of lines) {
      const trimmed = line.trim()
      if (!trimmed.startsWith('data:')) continue
      const data = trimmed.slice(5).trim()
      if (data === '[DONE]') { onDone(); return }
      try {
        const parsed = JSON.parse(data)
        if (parsed.content) onChunk(parsed.content)
        if (parsed.error) onError(parsed.error)
      } catch { /* skip malformed */ }
    }
  }
  onDone()
}
