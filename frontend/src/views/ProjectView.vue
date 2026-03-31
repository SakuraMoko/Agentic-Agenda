<template>
  <div class="layout">
    <AppSidebar />

    <main :class="['main-content', { 'sidebar-collapsed': uiStore.sidebarCollapsed }]">
      <!-- Header -->
      <div class="page-header">
        <div class="header-left">
          <router-link to="/" class="back-btn">
            <el-icon><ArrowLeft /></el-icon>
          </router-link>
          <div>
            <div class="project-title-row">
              <span class="project-dot" :style="{ background: project?.color ?? '#d4621a' }"></span>
              <h1 class="page-title">{{ project?.name ?? '加载中...' }}</h1>
            </div>
            <p class="page-subtitle">{{ pendingCount }} 项待完成</p>
          </div>
        </div>
        <button class="btn-new" @click="openCreate">
          <el-icon><Plus /></el-icon>
          新建任务
        </button>
      </div>

      <!-- Filter Bar -->
      <FilterBar @change="handleFilterChange" />

      <!-- Loading skeleton -->
      <div v-if="todoStore.loading" class="loading-state">
        <div class="skeleton" v-for="i in 3" :key="i"></div>
      </div>

      <!-- Empty state -->
      <div v-else-if="todoStore.todos.length === 0" class="empty-state">
        <div class="empty-icon">◈</div>
        <p class="empty-title">该项目暂无任务</p>
        <p class="empty-sub">添加第一个任务开始吧</p>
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useTodoStore } from '@/stores/todo'
import { useUiStore } from '@/stores/ui'
import AppSidebar from '@/components/AppSidebar.vue'
import FilterBar from '@/components/FilterBar.vue'
import TodoItem from '@/components/TodoItem.vue'
import TodoForm from '@/components/TodoForm.vue'
import * as projectApi from '@/api/project'
import type { Todo, Project, TodoFilterParams, CreateTodoPayload, UpdateTodoPayload } from '@/types'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const todoStore = useTodoStore()
const uiStore = useUiStore()

const project = ref<Project | null>(null)
const showForm = ref(false)
const editingTodo = ref<Todo | null>(null)

const projectId = computed(() => Number(route.params.id))
const pendingCount = computed(() => todoStore.pendingTodos.length)

async function loadProject() {
  try {
    const projects = await projectApi.getProjects()
    project.value = projects.find(p => p.id === projectId.value) ?? null
  } catch { /* guest */ }
}

async function loadTodos(extra?: TodoFilterParams) {
  await todoStore.fetchTodos({ project: projectId.value, ...extra })
}

onMounted(() => {
  loadProject()
  loadTodos()
})

watch(projectId, () => {
  loadProject()
  loadTodos()
})

function handleFilterChange(filter: TodoFilterParams) {
  loadTodos(filter)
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
    await todoStore.addTodo({ ...payload as CreateTodoPayload, project: projectId.value })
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

.header-left {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  color: var(--color-text-secondary);
  margin-top: 4px;
  transition: all var(--transition);
  text-decoration: none;
}
.back-btn:hover {
  border-color: var(--color-accent);
  color: var(--color-accent);
}

.project-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.project-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.page-subtitle {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  margin-top: 4px;
  padding-left: 22px;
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

.todo-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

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
