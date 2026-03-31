<template>
  <div class="ai-chat" :class="{ open: aiStore.open }">
    <Transition name="chat-float">
      <button
        v-if="!aiStore.open"
        class="chat-trigger"
        @click="handleTrigger"
      >
        <el-icon><ChatLineRound /></el-icon>
        <span>AI 助手</span>
      </button>
    </Transition>

    <Transition name="chat-panel">
      <section v-if="aiStore.open" class="chat-panel">
        <header class="chat-header">
          <div>
            <p class="chat-title">Agentic AI</p>
            <p class="chat-sub">自然语言管理 Todo</p>
          </div>
          <div class="chat-actions">
            <button class="icon-btn" title="清空对话" @click="aiStore.clearHistory()">
              <el-icon><Delete /></el-icon>
            </button>
            <button class="icon-btn" title="关闭" @click="aiStore.toggleChat()">
              <el-icon><Close /></el-icon>
            </button>
          </div>
        </header>

        <div ref="listRef" class="chat-list">
          <div v-if="aiStore.messages.length === 0" class="chat-empty">
            <p>试试这些指令：</p>
            <button @click="quickAsk('帮我创建一个明天下午3点截止的高优先级任务：完成项目报告')">
              创建任务
            </button>
            <button @click="quickAsk('把今天所有任务按优先级列出来')">
              查询任务
            </button>
            <button @click="quickAsk('把任务 1 标记为已完成')">
              更新任务
            </button>
          </div>

          <div
            v-for="m in aiStore.messages"
            :key="m.id"
            class="msg-row"
            :class="m.role"
          >
            <div class="msg-bubble">
              <div class="msg-role">{{ m.role === 'user' ? '你' : 'AI' }}</div>
              <div class="msg-content">{{ m.content || (m.role === 'assistant' && aiStore.streaming ? '思考中...' : '') }}</div>
            </div>
          </div>
        </div>

        <form class="chat-input-wrap" @submit.prevent="submit">
          <textarea
            v-model="input"
            rows="2"
            placeholder="告诉我你想做什么，例如：明天上午十点提醒我开会"
            :disabled="aiStore.streaming || authStore.isGuest"
            @keydown.enter.exact.prevent="submit"
            @keydown.enter.shift.exact.stop
          />
          <button type="submit" :disabled="!input.trim() || aiStore.streaming || authStore.isGuest">
            <el-icon v-if="!aiStore.streaming"><Promotion /></el-icon>
            <span v-else>发送中...</span>
          </button>
        </form>
      </section>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useAiStore } from '@/stores/ai'
import { useAuthStore } from '@/stores/auth'

const aiStore = useAiStore()
const authStore = useAuthStore()
const input = ref('')
const listRef = ref<HTMLElement | null>(null)

function handleTrigger() {
  if (authStore.isGuest) {
    ElMessage.warning('请登录后使用')
    return
  }
  aiStore.toggleChat()
}

async function submit() {
  if (authStore.isGuest) {
    ElMessage.warning('请登录后使用')
    return
  }

  const text = input.value.trim()
  if (!text || aiStore.streaming) return
  input.value = ''
  await aiStore.sendMessage(text)
}

function quickAsk(text: string) {
  input.value = text
  submit()
}

watch(
  () => authStore.isGuest,
  (isGuest) => {
    if (isGuest && aiStore.open) {
      aiStore.toggleChat()
    }
  }
)

watch(
  () => aiStore.messages.length,
  async () => {
    await nextTick()
    if (listRef.value) listRef.value.scrollTop = listRef.value.scrollHeight
  }
)

watch(
  () => aiStore.open,
  async (open) => {
    if (!open) return
    await nextTick()
    if (listRef.value) listRef.value.scrollTop = listRef.value.scrollHeight
  }
)
</script>

<style scoped>
.ai-chat {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 300;
}

.chat-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border: 1px solid var(--color-border);
  background: var(--color-accent);
  color: #fff;
  border-radius: 999px;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  font-weight: 600;
}

.chat-panel {
  width: min(420px, calc(100vw - 24px));
  height: min(640px, calc(100vh - 30px));
  border: 1px solid var(--color-border);
  border-radius: 16px;
  background: var(--color-surface);
  box-shadow: var(--shadow-md);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 14px 12px;
  border-bottom: 1px solid var(--color-border);
  background: linear-gradient(120deg, var(--color-surface), var(--color-surface-2));
}

.chat-title { font-size: 0.96rem; font-weight: 700; color: var(--color-text); }
.chat-sub { font-size: 0.76rem; color: var(--color-text-secondary); }

.chat-actions { display: flex; gap: 6px; }
.icon-btn {
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  width: 30px;
  height: 30px;
  border-radius: 8px;
  cursor: pointer;
}

.chat-list {
  flex: 1;
  overflow-y: auto;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.chat-empty {
  border: 1px dashed var(--color-border);
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.chat-empty p { color: var(--color-text-secondary); font-size: 0.84rem; }
.chat-empty button {
  border: 1px solid var(--color-border);
  background: var(--color-surface-2);
  color: var(--color-text);
  border-radius: 10px;
  padding: 8px 10px;
  cursor: pointer;
  text-align: left;
}

.msg-row { display: flex; }
.msg-row.user { justify-content: flex-end; }
.msg-row.assistant { justify-content: flex-start; }

.msg-bubble {
  max-width: 85%;
  border-radius: 12px;
  border: 1px solid var(--color-border);
  padding: 8px 10px;
}
.msg-row.user .msg-bubble {
  background: var(--color-accent-light);
  border-color: color-mix(in oklab, var(--color-accent), white 70%);
}
.msg-row.assistant .msg-bubble {
  background: var(--color-surface-2);
}

.msg-role {
  font-size: 0.72rem;
  color: var(--color-text-secondary);
  margin-bottom: 4px;
}
.msg-content {
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.5;
  font-size: 0.9rem;
}

.chat-input-wrap {
  border-top: 1px solid var(--color-border);
  padding: 10px;
  display: flex;
  gap: 8px;
  background: var(--color-surface);
}

.chat-input-wrap textarea {
  flex: 1;
  resize: none;
  border: 1px solid var(--color-border);
  border-radius: 10px;
  background: var(--color-surface-2);
  color: var(--color-text);
  padding: 8px 10px;
  font-family: var(--font-sans);
}

.chat-input-wrap button {
  width: 88px;
  border: none;
  border-radius: 10px;
  background: var(--color-accent);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.chat-input-wrap button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.chat-float-enter-active,
.chat-float-leave-active,
.chat-panel-enter-active,
.chat-panel-leave-active { transition: all .18s ease; }
.chat-float-enter-from,
.chat-float-leave-to,
.chat-panel-enter-from,
.chat-panel-leave-to {
  opacity: 0;
  transform: translateY(8px) scale(0.98);
}
</style>
