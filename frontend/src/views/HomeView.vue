<template>
  <div class="layout">
    <AppSidebar />

    <main :class="['main-content', { 'sidebar-collapsed': uiStore.sidebarCollapsed }]">
      <!-- Header -->
      <div class="page-header">
        <div>
          <h1 class="page-title">所有任务</h1>
          <p class="page-subtitle">
            {{ pendingCount }} 项待完成
            <span v-if="authStore.isGuest" class="guest-badge">游客模式</span>
          </p>
        </div>
        <button class="btn-new" @click="openCreate">
          <el-icon><Plus /></el-icon>
          新建任务
        </button>
      </div>

      <!-- Filter Bar -->
      <FilterBar @change="handleFilterChange" />

      <!-- Stats -->
      <div class="stats-row">
        <div class="stat-chip">
          <span class="stat-num">{{ todoStore.todos.length }}</span>
          <span class="stat-label">全部</span>
        </div>
        <div class="stat-chip pending">
          <span class="stat-num">{{ todoStore.pendingTodos.length }}</span>
          <span class="stat-label">待处理</span>
        </div>
        <div class="stat-chip done">
          <span class="stat-num">{{ todoStore.doneTodos.length }}</span>
          <span class="stat-label">已完成</span>
        </div>
      </div>

      <!-- Loading skeleton -->
      <div v-if="todoStore.loading" class="loading-state">
        <div class="skeleton" v-for="i in 4" :key="i"></div>
      </div>

      <!-- Empty state -->
      <div v-else-if="todoStore.todos.length === 0" class="empty-state">
        <div class="empty-icon">✦</div>
        <p class="empty-title">还没有任务</p>
        <p class="empty-sub">点击「新建任务」开始规划你的一天</p>
        <button class="btn-new" @click="openCreate">
          <el-icon><Plus /></el-icon>
          新建任务
        </button>
      </div>

      <!-- Todo List -->
      <TransitionGroup v-else name="todo-list" tag="div" class="todo-list">
        <TodoItem
          v-for="(todo, i) in todoStore.todos"
          :key="todo.id"
          :todo="todo"
          :delay="i * 40"
          @toggle="todoStore.toggleTodo"
          @edit="openEdit"
          @delete="handleDelete"
        />
      </TransitionGroup>
    </main>

    <!-- Form Dialog -->
    <TodoForm
      v-model="showForm"
      :todo="editingTodo"
      @submit="handleFormSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useTodoStore } from '@/stores/todo'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import AppSidebar from '@/components/AppSidebar.vue'
import FilterBar from '@/components/FilterBar.vue'
import TodoItem from '@/components/TodoItem.vue'
import TodoForm from '@/components/TodoForm.vue'
import type { Todo, TodoFilterParams, CreateTodoPayload, UpdateTodoPayload } from '@/types'
import { ElMessageBox } from 'element-plus'

const todoStore = useTodoStore()
const authStore = useAuthStore()
const uiStore = useUiStore()

const showForm = ref(false)
const editingTodo = ref<Todo | null>(null)
const pendingCount = computed(() => todoStore.pendingTodos.length)

onMounted(() => todoStore.fetchTodos())

function handleFilterChange(filter: TodoFilterParams) {
  todoStore.fetchTodos(filter)
}

function openCreate() {
  editingTodo.value = null
  showForm.value = true
}

function openEdit(todo: Todo) {
  editingTodo.value = todo
  showForm.value = true
}

async function handleDelete(id: number) {
  try {
    await ElMessageBox.confirm('确认删除这条任务？', '删除确认', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    todoStore.removeTodo(id)
  } catch { /* cancelled */ }
}

async function handleFormSubmit(payload: CreateTodoPayload | UpdateTodoPayload) {
  if (editingTodo.value) {
    await todoStore.editTodo(editingTodo.value.id, payload as UpdateTodoPayload)
  } else {
    await todoStore.addTodo(payload as CreateTodoPayload)
  }
  editingTodo.value = null
}
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-subtitle {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.guest-badge {
  font-size: 0.72rem;
  font-weight: 600;
  padding: 2px 8px;
  background: var(--color-accent-light);
  color: var(--color-accent);
  border-radius: 20px;
}

.btn-new {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  background: var(--color-accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background var(--transition);
}
.btn-new:hover { background: var(--color-accent-hover); }

.stats-row {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.stat-chip {
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding: 8px 16px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
}

.stat-chip.pending { border-color: var(--color-medium); }
.stat-chip.done    { border-color: var(--color-low); }

.stat-num {
  font-size: 1.4rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--color-text);
}

.stat-label {
  font-size: 0.8rem;
  color: var(--color-text-secondary);
}

.todo-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* Loading skeleton */
.loading-state {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.skeleton {
  height: 68px;
  background: linear-gradient(
    90deg,
    var(--color-surface) 25%,
    var(--color-surface-2) 50%,
    var(--color-surface) 75%
  );
  background-size: 200% 100%;
  border-radius: var(--radius);
  border: 1px solid var(--color-border);
  animation: shimmer 1.4s infinite;
}

@keyframes shimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Empty state */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 12px;
  text-align: center;
}

.empty-icon {
  font-size: 3rem;
  color: var(--color-border);
  margin-bottom: 8px;
}

.empty-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--color-text);
}

.empty-sub {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  margin-bottom: 16px;
}
</style>
