<template>
  <div
    :class="['todo-item', { done: todo.status === 'done' }]"
    :style="{ '--delay': delay + 'ms' }"
  >
    <!-- Checkbox -->
    <button class="check-btn" @click="emit('toggle', todo.id)">
      <span class="check-circle" :class="{ checked: todo.status === 'done' }">
        <svg v-if="todo.status === 'done'" width="10" height="10" viewBox="0 0 10 10" fill="none">
          <path d="M1.5 5L4 7.5L8.5 2.5" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </span>
    </button>

    <!-- Content -->
    <div class="todo-content" @click="emit('edit', todo)">
      <div class="todo-title">{{ todo.title }}</div>
      <div class="todo-meta">
        <!-- Priority -->
        <span :class="['priority-badge', todo.priority]">
          {{ PRIORITY_LABEL[todo.priority] }}
        </span>
        <!-- Due date -->
        <span v-if="todo.due_date" class="meta-chip" :class="{ overdue: isOverdue }">
          <el-icon><Calendar /></el-icon>
          {{ formatDate(todo.due_date) }}
        </span>
        <!-- Project -->
        <span v-if="todo.project" class="meta-chip">
          <span class="dot" :style="{ background: todo.project.color }"></span>
          {{ todo.project.name }}
        </span>
        <!-- Tags -->
        <span v-for="tag in todo.tags" :key="tag.id" class="tag-chip">
          #{{ tag.name }}
        </span>
      </div>
    </div>

    <!-- Actions -->
    <div class="todo-actions">
      <button class="action-btn" @click="emit('edit', todo)" title="编辑">
        <el-icon><Edit /></el-icon>
      </button>
      <button class="action-btn danger" @click="emit('delete', todo.id)" title="删除">
        <el-icon><Delete /></el-icon>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Todo } from '@/types'
import dayjs from 'dayjs'

const props = defineProps<{
  todo: Todo
  delay?: number
}>()

const emit = defineEmits<{
  toggle: [id: number]
  edit: [todo: Todo]
  delete: [id: number]
}>()

const PRIORITY_LABEL: Record<string, string> = {
  low: '低',
  medium: '中',
  high: '高',
}

const isOverdue = computed(() => {
  if (!props.todo.due_date || props.todo.status === 'done') return false
  return dayjs(props.todo.due_date).isBefore(dayjs(), 'day')
})

function formatDate(date: string) {
  const d = dayjs(date)
  const today = dayjs()
  if (d.isSame(today, 'day')) return '今天'
  if (d.isSame(today.add(1, 'day'), 'day')) return '明天'
  return d.format('MM/DD')
}
</script>

<style scoped>
.todo-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  cursor: default;
  transition: box-shadow var(--transition), border-color var(--transition);
  animation: fadeInUp 0.3s ease both;
  animation-delay: var(--delay, 0ms);
}

.todo-item:hover {
  box-shadow: var(--shadow);
  border-color: var(--color-text-secondary);
}

.todo-item.done {
  opacity: 0.55;
}

.todo-item.done .todo-title {
  text-decoration: line-through;
  color: var(--color-text-secondary);
}

.check-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 2px;
  margin-top: 1px;
  flex-shrink: 0;
}

.check-circle {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 2px solid var(--color-border);
  background: transparent;
  transition: all var(--transition);
}

.check-circle.checked {
  background: var(--color-accent);
  border-color: var(--color-accent);
}

.check-circle:hover {
  border-color: var(--color-accent);
}

.todo-content {
  flex: 1;
  min-width: 0;
  cursor: pointer;
}

.todo-title {
  font-size: 0.925rem;
  font-weight: 500;
  color: var(--color-text);
  margin-bottom: 6px;
  line-height: 1.4;
}

.todo-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.meta-chip {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 0.78rem;
  color: var(--color-text-secondary);
  background: var(--color-surface-2);
  padding: 2px 7px;
  border-radius: 20px;
}

.meta-chip.overdue {
  color: var(--color-high);
  background: var(--color-accent-light);
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.tag-chip {
  font-size: 0.75rem;
  color: var(--color-accent);
  background: var(--color-accent-light);
  padding: 2px 7px;
  border-radius: 20px;
  font-family: var(--font-mono);
}

.todo-actions {
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity var(--transition);
  flex-shrink: 0;
}

.todo-item:hover .todo-actions {
  opacity: 1;
}

.action-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-text-secondary);
  padding: 4px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  transition: color var(--transition), background var(--transition);
}

.action-btn:hover {
  color: var(--color-text);
  background: var(--color-surface-2);
}

.action-btn.danger:hover {
  color: var(--color-high);
  background: var(--color-accent-light);
}
</style>
