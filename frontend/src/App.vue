<template>
  <el-config-provider :locale="zhCn">
    <div :class="['app-wrapper', { 'dark-mode': uiStore.isDark }]">
      <RouterView />
      <AIChatBox v-if="route.name !== 'login'" />
    </div>
  </el-config-provider>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { useRoute } from 'vue-router'
import { useUiStore } from '@/stores/ui'
import { useAuthStore } from '@/stores/auth'
import AIChatBox from '@/components/AIChatBox.vue'

const uiStore = useUiStore()
const route = useRoute()
const authStore = useAuthStore()

onMounted(() => {
  if (authStore.token && !authStore.user) {
    authStore.fetchUser()
  }
})
</script>

<style>
.app-wrapper {
  min-height: 100vh;
  transition: background-color 0.3s, color 0.3s;
}
</style>
