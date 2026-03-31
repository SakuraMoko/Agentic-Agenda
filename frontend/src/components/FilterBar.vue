<template>
  <div class="filter-bar">
    <!-- Search -->
    <div class="search-wrap">
      <el-icon class="search-icon"><Search /></el-icon>
      <input
        v-model="localFilter.search"
        class="search-input"
        placeholder="搜索任务..."
        @input="emit('change', { ...localFilter })"
      />
    </div>

    <div class="filters">
      <!-- Status -->
      <select v-model="localFilter.status" class="filter-select" @change="emit('change', { ...localFilter })">
        <option value="">全部状态</option>
        <option value="pending">待处理</option>
        <option value="in_progress">进行中</option>
        <option value="done">已完成</option>
      </select>

      <!-- Priority -->
      <select v-model="localFilter.priority" class="filter-select" @change="emit('change', { ...localFilter })">
        <option value="">全部优先级</option>
        <option value="high">高优先级</option>
        <option value="medium">中优先级</option>
        <option value="low">低优先级</option>
      </select>

      <!-- Sort -->
      <select v-model="localFilter.ordering" class="filter-select" @change="emit('change', { ...localFilter })">
        <option value="-created_at">最新创建</option>
        <option value="created_at">最早创建</option>
        <option value="due_date">截止日期</option>
        <option value="-priority">优先级降序</option>
      </select>

      <!-- Reset -->
      <button class="btn-reset" @click="handleReset">重置</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import type { TodoFilterParams } from '@/types'

const emit = defineEmits<{
  change: [filter: TodoFilterParams]
}>()

const localFilter = reactive<TodoFilterParams & { search?: string }>({ 
  search: '',
  status: undefined,
  priority: undefined,
  ordering: '-created_at',
})

function handleReset() {
  localFilter.search = ''
  localFilter.status = undefined
  localFilter.priority = undefined
  localFilter.ordering = '-created_at'
  emit('change', { ...localFilter })
}
</script>

<style scoped>
.filter-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.search-wrap {
  position: relative;
  flex: 1;
  min-width: 200px;
}

.search-icon {
  position: absolute;
  left: 10px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--color-text-secondary);
  font-size: 14px;
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 9px 12px 9px 32px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  outline: none;
  transition: border-color var(--transition);
}

.search-input:focus {
  border-color: var(--color-accent);
}

.search-input::placeholder {
  color: var(--color-text-secondary);
}

.filters {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.filter-select {
  padding: 8px 28px 8px 10px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  outline: none;
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' fill='none'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%239da5ae' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 9px center;
  transition: border-color var(--transition);
}

.filter-select:focus {
  border-color: var(--color-accent);
}

.btn-reset {
  padding: 8px 14px;
  background: none;
  border: 1px dashed var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  cursor: pointer;
  transition: all var(--transition);
}

.btn-reset:hover {
  border-color: var(--color-accent);
  color: var(--color-accent);
}
</style>
