<template>
  <aside :class="['sidebar', { collapsed: uiStore.sidebarCollapsed }]">
    <!-- Logo -->
    <div class="sidebar-logo">
      <span class="logo-icon">⬡</span>
      <Transition name="label-fade">
        <span v-if="!uiStore.sidebarCollapsed" class="logo-text">Agentic</span>
      </Transition>
    </div>

    <!-- Nav -->
    <nav class="sidebar-nav">
      <router-link to="/" class="nav-item" :class="{ active: route.path === '/' }">
        <el-icon><HomeFilled /></el-icon>
        <Transition name="label-fade">
          <span v-if="!uiStore.sidebarCollapsed">所有任务</span>
        </Transition>
      </router-link>
    </nav>

    <!-- Projects -->
    <div class="sidebar-section" v-if="!uiStore.sidebarCollapsed">
      <div class="section-header">
        <span class="section-label">项目</span>
        <button class="btn-add-project" @click="showProjectDialog = true" title="新建项目">
          <el-icon><Plus /></el-icon>
        </button>
      </div>
      <div class="project-list">
        <router-link
          v-for="project in projects"
          :key="project.id"
          :to="`/project/${project.id}`"
          class="nav-item project-item"
          :class="{ active: String(route.params.id) === String(project.id) }"
        >
          <span class="project-dot" :style="{ background: project.color }"></span>
          <span class="project-name">{{ project.name }}</span>
          <span class="project-count">{{ project.todo_count ?? 0 }}</span>
        </router-link>
      </div>
    </div>

    <div class="sidebar-bottom">
      <!-- User info -->
      <div v-if="authStore.isLoggedIn && authStore.user" class="user-card">
        <img class="user-avatar" :src="DEFAULT_AVATAR" alt="avatar" />

        <Transition name="label-fade">
          <div v-if="!uiStore.sidebarCollapsed" class="user-meta">
            <p class="user-name">{{ displayName }}</p>
            <button class="btn-logout" @click="handleLogout">退出登录</button>
          </div>
        </Transition>

        <button
          v-if="uiStore.sidebarCollapsed"
          class="icon-btn user-logout-mini"
          title="退出登录"
          @click="handleLogout"
        >
          <el-icon><SwitchButton /></el-icon>
        </button>
      </div>

      <!-- Guest login -->
      <router-link v-if="authStore.isGuest" to="/login" class="nav-item login-item">
        <el-icon><User /></el-icon>
        <Transition name="label-fade">
          <span v-if="!uiStore.sidebarCollapsed">登录 / 注册</span>
        </Transition>
      </router-link>

      <!-- Dark mode toggle -->
      <button class="nav-item icon-btn" @click="uiStore.toggleDark()">
        <el-icon><Sunny v-if="uiStore.isDark" /><Moon v-else /></el-icon>
        <Transition name="label-fade">
          <span v-if="!uiStore.sidebarCollapsed">{{ uiStore.isDark ? '亮色模式' : '暗色模式' }}</span>
        </Transition>
      </button>

      <!-- Collapse toggle -->
      <button class="nav-item icon-btn" @click="uiStore.toggleSidebar()">
        <el-icon><Fold v-if="!uiStore.sidebarCollapsed" /><Expand v-else /></el-icon>
        <Transition name="label-fade">
          <span v-if="!uiStore.sidebarCollapsed">收起侧边栏</span>
        </Transition>
      </button>
    </div>
  </aside>

  <!-- New Project Dialog -->
  <el-dialog v-model="showProjectDialog" title="新建项目" width="360px">
    <div class="project-form">
      <div class="form-field">
        <label>项目名称</label>
        <el-input v-model="newProjectName" placeholder="例如：工作、学习..." />
      </div>
      <div class="form-field">
        <label>颜色</label>
        <div class="color-picker">
          <button
            v-for="color in COLORS"
            :key="color"
            class="color-swatch"
            :class="{ selected: newProjectColor === color }"
            :style="{ background: color }"
            @click="newProjectColor = color"
          ></button>
        </div>
      </div>
    </div>
    <template #footer>
      <el-button @click="showProjectDialog = false">取消</el-button>
      <el-button type="primary" @click="handleCreateProject" :loading="creating">创建</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUiStore } from '@/stores/ui'
import { useAuthStore } from '@/stores/auth'
import * as authApi from '@/api/auth'
import * as projectApi from '@/api/project'
import type { Project } from '@/types'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const uiStore = useUiStore()
const authStore = useAuthStore()

const projects = ref<Project[]>([])
const showProjectDialog = ref(false)
const newProjectName = ref('')
const newProjectColor = ref('#d4621a')
const creating = ref(false)

const DEFAULT_AVATAR = '/touxiang.jpg'
const displayName = computed(() => authStore.user?.username || '用户')

const COLORS = [
  '#d4621a', '#5da85d', '#d4a017', '#4a90d9',
  '#9b59b6', '#e74c3c', '#1abc9c', '#e67e22',
]

onMounted(async () => {
  if (authStore.isGuest) {
    projects.value = []
    return
  }

  try {
    projects.value = await projectApi.getProjects()
  } catch {
    projects.value = []
  }
})

async function handleCreateProject() {
  if (authStore.isGuest) {
    ElMessage.info('游客模式下暂不支持项目，请先登录')
    return
  }

  if (!newProjectName.value.trim()) {
    ElMessage.warning('请输入项目名称')
    return
  }

  creating.value = true
  try {
    const p = await projectApi.createProject(newProjectName.value.trim(), newProjectColor.value)
    projects.value.push(p)
    showProjectDialog.value = false
    newProjectName.value = ''
    ElMessage.success('项目已创建')
  } catch {
    ElMessage.error('创建失败')
  } finally {
    creating.value = false
  }
}

async function handleLogout() {
  try {
    if (authStore.token) await authApi.logout()
  } catch {
    // ignore
  }
  authStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  width: var(--sidebar-width);
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  padding: 16px 12px;
  gap: 4px;
  transition: width var(--transition);
  z-index: 100;
  overflow: hidden;
}

.sidebar.collapsed {
  width: 64px;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 8px 16px;
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 8px;
}

.logo-icon {
  font-size: 1.5rem;
  color: var(--color-accent);
  flex-shrink: 0;
}

.logo-text {
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  white-space: nowrap;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  text-decoration: none;
  transition: background var(--transition), color var(--transition);
  white-space: nowrap;
  overflow: hidden;
}

.nav-item:hover {
  background: var(--color-surface-2);
  color: var(--color-text);
}

.nav-item.active {
  background: var(--color-accent-light);
  color: var(--color-accent);
}

.sidebar-section {
  flex: 1;
  overflow-y: auto;
  margin-top: 8px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 10px;
  margin-bottom: 4px;
}

.section-label {
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-text-secondary);
}

.btn-add-project {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-text-secondary);
  display: flex;
  align-items: center;
  padding: 2px;
  border-radius: 4px;
  transition: color var(--transition);
}
.btn-add-project:hover { color: var(--color-accent); }

.project-list { display: flex; flex-direction: column; gap: 2px; }

.project-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.project-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.project-name {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.project-count {
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  background: var(--color-surface-2);
  padding: 1px 6px;
  border-radius: 10px;
}

.sidebar-bottom {
  margin-top: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-top: 8px;
  border-top: 1px solid var(--color-border);
}

.user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
  background: var(--color-surface-2);
}

.user-avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  object-fit: cover;
  flex-shrink: 0;
  border: 1px solid var(--color-border);
}

.user-meta {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-name {
  margin: 0;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--color-text);
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-logout {
  border: none;
  background: transparent;
  color: var(--color-accent);
  font-size: 0.78rem;
  text-align: left;
  cursor: pointer;
  padding: 0;
}

.user-logout-mini {
  margin-left: auto;
  width: 28px;
  height: 28px;
  border-radius: 8px;
  border: 1px solid var(--color-border);
}

.icon-btn { font-family: var(--font-sans); }

.login-item {
  border: 1px solid var(--color-border);
  color: var(--color-accent);
}

.login-item:hover {
  border-color: var(--color-accent);
  background: var(--color-accent-light);
}

.project-form { display: flex; flex-direction: column; gap: 16px; }

.form-field { display: flex; flex-direction: column; gap: 6px; }

.form-field label {
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.color-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.color-swatch {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 2px solid transparent;
  cursor: pointer;
  transition: transform var(--transition), border-color var(--transition);
}

.color-swatch:hover { transform: scale(1.15); }

.color-swatch.selected {
  border-color: var(--color-text);
  transform: scale(1.15);
}

/* Transition */
.label-fade-enter-active,
.label-fade-leave-active { transition: opacity 0.15s ease; }
.label-fade-enter-from,
.label-fade-leave-to { opacity: 0; }
</style>
