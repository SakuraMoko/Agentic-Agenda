<template>
  <el-dialog
    :model-value="modelValue"
    @update:model-value="emit('update:modelValue', $event)"
    :title="todo ? '编辑任务' : '新建任务'"
    width="520px"
    @close="handleClose"
  >
    <form class="todo-form" @submit.prevent="handleSubmit">
      <!-- Title -->
      <div class="form-field">
        <label>任务标题 <span class="required">*</span></label>
        <input
          v-model="form.title"
          class="field-input"
          placeholder="做什么？"
          autofocus
        />
      </div>

      <!-- Description -->
      <div class="form-field">
        <label>描述</label>
        <textarea
          v-model="form.description"
          class="field-input field-textarea"
          placeholder="添加更多细节..."
          rows="3"
        />
      </div>

      <div class="form-row">
        <!-- Priority -->
        <div class="form-field">
          <label>优先级</label>
          <select v-model="form.priority" class="field-select">
            <option value="low">低</option>
            <option value="medium">中</option>
            <option value="high">高</option>
          </select>
        </div>

        <!-- Due date -->
        <div class="form-field">
          <label>截止日期</label>
          <input
            v-model="form.due_date"
            type="date"
            class="field-input"
          />
        </div>
      </div>

      <!-- Status (edit only) -->
      <div class="form-field" v-if="todo">
        <label>状态</label>
        <div class="status-group">
          <button
            v-for="s in STATUS_OPTIONS"
            :key="s.value"
            type="button"
            :class="['status-btn', { active: form.status === s.value }]"
            @click="form.status = s.value"
          >
            {{ s.label }}
          </button>
        </div>
      </div>

      <div class="form-actions">
        <button type="button" class="btn-cancel" @click="emit('update:modelValue', false)">
          取消
        </button>
        <button type="submit" class="btn-submit" :disabled="!form.title.trim() || submitting">
          <span v-if="submitting" class="spinner"></span>
          {{ todo ? '保存' : '创建' }}
        </button>
      </div>
    </form>
  </el-dialog>
</template>

<script setup lang="ts">
import { reactive, watch, ref } from 'vue'
import type { Todo, CreateTodoPayload, UpdateTodoPayload, TodoStatus, TodoPriority } from '@/types'

const props = defineProps<{
  modelValue: boolean
  todo?: Todo | null
}>()

const emit = defineEmits<{
  'update:modelValue': [val: boolean]
  submit: [payload: CreateTodoPayload | UpdateTodoPayload]
}>()

const submitting = ref(false)

const STATUS_OPTIONS: { value: TodoStatus; label: string }[] = [
  { value: 'pending', label: '待处理' },
  { value: 'in_progress', label: '进行中' },
  { value: 'done', label: '已完成' },
]

const form = reactive({
  title: '',
  description: '',
  priority: 'medium' as TodoPriority,
  due_date: '',
  status: 'pending' as TodoStatus,
})

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      if (props.todo) {
        form.title = props.todo.title
        form.description = props.todo.description
        form.priority = props.todo.priority
        form.due_date = props.todo.due_date ?? ''
        form.status = props.todo.status
      } else {
        form.title = ''
        form.description = ''
        form.priority = 'medium'
        form.due_date = ''
        form.status = 'pending'
      }
    }
  }
)

async function handleSubmit() {
  if (!form.title.trim()) return
  submitting.value = true
  try {
    const payload = {
      title: form.title.trim(),
      description: form.description,
      priority: form.priority,
      due_date: form.due_date || undefined,
      ...(props.todo ? { status: form.status } : {}),
    }
    emit('submit', payload)
    emit('update:modelValue', false)
  } finally {
    submitting.value = false
  }
}

function handleClose() {
  emit('update:modelValue', false)
}
</script>

<style scoped>
.todo-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
}

.form-field label {
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.required { color: var(--color-high); }

.form-row {
  display: flex;
  gap: 12px;
}

.field-input,
.field-select {
  padding: 9px 12px;
  background: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  outline: none;
  transition: border-color var(--transition);
  width: 100%;
}

.field-input:focus,
.field-select:focus {
  border-color: var(--color-accent);
}

.field-textarea {
  resize: vertical;
  min-height: 80px;
  line-height: 1.5;
}

.field-select { cursor: pointer; }

.status-group {
  display: flex;
  gap: 8px;
}

.status-btn {
  flex: 1;
  padding: 8px;
  background: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  cursor: pointer;
  transition: all var(--transition);
}

.status-btn.active {
  background: var(--color-accent-light);
  border-color: var(--color-accent);
  color: var(--color-accent);
  font-weight: 600;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 4px;
}

.btn-cancel {
  padding: 9px 18px;
  background: none;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  cursor: pointer;
  transition: all var(--transition);
}

.btn-cancel:hover {
  border-color: var(--color-text-secondary);
  color: var(--color-text);
}

.btn-submit {
  padding: 9px 22px;
  background: var(--color-accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background var(--transition);
}

.btn-submit:hover:not(:disabled) { background: var(--color-accent-hover); }
.btn-submit:disabled { opacity: 0.55; cursor: not-allowed; }

.spinner {
  width: 13px; height: 13px;
  border: 2px solid rgba(255,255,255,0.4);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
</style>
