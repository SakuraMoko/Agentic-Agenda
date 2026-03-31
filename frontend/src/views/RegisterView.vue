<template>
  <div class="login-page">
    <div class="login-bg">
      <div class="bg-grid"></div>
      <div class="bg-orb orb-1"></div>
      <div class="bg-orb orb-2"></div>
    </div>

    <div class="login-card fade-in-up">
      <div class="login-header">
        <div class="logo">
          <span class="logo-icon">⬡</span>
          <span class="logo-text">创建账号</span>
        </div>
        <p class="tagline">邮箱注册后即可使用 AI 助手</p>
      </div>

      <form class="login-form" @submit.prevent="handleRegister">
        <div class="form-field">
          <label>邮箱</label>
          <input v-model="form.email" type="email" placeholder="输入邮箱" />
        </div>

        <!-- 邮箱验证码在邮箱下方，右侧是图形验证码 -->
        <div class="verify-row">
          <div class="verify-col">
            <label>邮箱验证码</label>
            <input v-model="form.email_code" type="text" placeholder="输入邮箱验证码" />
            <button type="button" class="btn-code" :disabled="countdown > 0 || !captchaKey" @click="handleSendEmailCode">
              {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
            </button>
          </div>

          <div class="verify-col">
            <label>图形验证码</label>
            <div class="captcha-inline">
              <input v-model="form.captcha_code" type="text" placeholder="输入图形验证码" />
              <button class="captcha-box" type="button" @click="loadCaptcha" v-html="captchaSvg"></button>
            </div>
          </div>
        </div>

        <div class="form-field">
          <label>用户名</label>
          <input v-model="form.username" type="text" placeholder="输入用户名" />
        </div>

        <div class="form-field">
          <label>密码</label>
          <input v-model="form.password" type="password" placeholder="输入密码" />
        </div>

        <div class="form-field">
          <label>确认密码</label>
          <input v-model="form.confirm_password" type="password" placeholder="再次输入密码" />
        </div>

        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>

        <button type="submit" class="btn-primary" :disabled="loading">
          <span v-if="loading" class="spinner"></span>
          {{ loading ? '注册中...' : '注册并登录' }}
        </button>
      </form>

      <p class="login-footer">
        已有账号？
        <router-link to="/login" class="link">去登录</router-link>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import * as authApi from '@/api/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const errorMsg = ref('')
const captchaSvg = ref('点击加载')
const captchaKey = ref('')
const countdown = ref(0)
let timer: number | null = null

const form = reactive({
  email: '',
  email_code: '',
  username: '',
  password: '',
  confirm_password: '',
  captcha_code: '',
})

function extractErrorMessage(data: any): string {
  if (!data) return '请求失败'
  if (typeof data === 'string') return data
  if (typeof data.detail === 'string') return data.detail

  for (const key of Object.keys(data)) {
    const val = data[key]
    if (Array.isArray(val) && val.length > 0) return String(val[0])
    if (typeof val === 'string') return val
  }

  return '请求失败'
}

async function loadCaptcha() {
  try {
    const res = await authApi.getCaptcha()
    captchaKey.value = res.captcha_key
    captchaSvg.value = res.captcha_svg
  } catch {
    ElMessage.error('获取验证码失败')
  }
}

async function handleSendEmailCode() {
  if (!form.email.trim() || !form.captcha_code.trim() || !captchaKey.value) {
    ElMessage.warning('请先填写邮箱和图形验证码')
    return
  }

  try {
    const res = await authApi.sendEmailCode({
      email: form.email.trim(),
      captcha_key: captchaKey.value,
      captcha_code: form.captcha_code.trim(),
    })
    ElMessage.success(res.detail)

    if (res.dev_email_code) {
      form.email_code = res.dev_email_code
      ElMessage.info(`开发环境验证码：${res.dev_email_code}`)
    }

    // 发送成功后刷新图形验证码，避免重复使用旧验证码
    form.captcha_code = ''
    await loadCaptcha()

    countdown.value = 60
    timer = window.setInterval(() => {
      countdown.value -= 1
      if (countdown.value <= 0 && timer) {
        clearInterval(timer)
        timer = null
      }
    }, 1000)
  } catch (e: any) {
    ElMessage.error(extractErrorMessage(e?.response?.data) || '发送失败')
    loadCaptcha()
  }
}

async function handleRegister() {
  errorMsg.value = ''
  if (!form.email || !form.username || !form.password || !form.confirm_password || !form.email_code || !form.captcha_code) {
    errorMsg.value = '请完整填写注册信息'
    return
  }

  loading.value = true
  try {
    const res = await authApi.register({
      email: form.email.trim(),
      username: form.username.trim(),
      password: form.password,
      confirm_password: form.confirm_password,
      email_code: form.email_code.trim(),
      captcha_key: captchaKey.value,
      captcha_code: form.captcha_code.trim(),
    })

    authStore.setToken(res.access)
    await authStore.fetchUser()
    ElMessage.success('注册成功，已自动登录')
    router.push('/')
  } catch (e: any) {
    errorMsg.value = extractErrorMessage(e?.response?.data) || '注册失败'
    loadCaptcha()
  } finally {
    loading.value = false
  }
}

onMounted(() => loadCaptcha())
onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg);
  position: relative;
  overflow: hidden;
}

.login-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(var(--color-border) 1px, transparent 1px),
    linear-gradient(90deg, var(--color-border) 1px, transparent 1px);
  background-size: 40px 40px;
  opacity: 0.4;
}

.bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.12;
}

.orb-1 { width: 400px; height: 400px; background: var(--color-accent); top: -100px; right: -100px; }
.orb-2 { width: 300px; height: 300px; background: #5da85d; bottom: -80px; left: -80px; }

.login-card {
  position: relative;
  z-index: 1;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 16px;
  padding: 32px;
  width: 100%;
  max-width: 560px;
  box-shadow: var(--shadow-md);
}

.login-header { text-align: center; margin-bottom: 22px; }
.logo { display: inline-flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.logo-icon { font-size: 1.8rem; color: var(--color-accent); }
.logo-text { font-size: 1.3rem; font-weight: 700; letter-spacing: -0.03em; color: var(--color-text); }
.tagline { font-size: 0.875rem; color: var(--color-text-secondary); margin-top: 4px; }

.login-form { display: flex; flex-direction: column; gap: 12px; }
.form-field, .verify-col { display: flex; flex-direction: column; gap: 6px; }
.form-field label, .verify-col label {
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.form-field input,
.verify-col input {
  padding: 10px 12px;
  background: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: 0.925rem;
  outline: none;
}

.verify-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.captcha-inline {
  display: grid;
  grid-template-columns: 1fr 132px;
  gap: 8px;
  align-items: center;
}

.btn-code {
  margin-top: 6px;
  height: 40px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  background: var(--color-surface-2);
  color: var(--color-text);
  cursor: pointer;
}

.btn-code:disabled { opacity: .6; cursor: not-allowed; }

.captcha-box {
  width: 132px;
  height: 40px;
  border: 1px solid var(--color-border);
  background: var(--color-surface-2);
  border-radius: var(--radius-sm);
  cursor: pointer;
  overflow: hidden;
}

.error-msg {
  font-size: 0.82rem;
  color: var(--color-high);
  padding: 8px 12px;
  background: var(--color-accent-light);
  border-radius: var(--radius-sm);
}

.btn-primary {
  width: 100%;
  padding: 11px;
  background: var(--color-accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-sans);
  font-size: 0.925rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.btn-primary:disabled { opacity: .6; cursor: not-allowed; }

.spinner {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.4);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.login-footer {
  text-align: center;
  margin-top: 18px;
  font-size: 0.82rem;
  color: var(--color-text-secondary);
}

.link { color: var(--color-accent); }

@media (max-width: 640px) {
  .login-card { max-width: 94vw; padding: 22px; }
  .verify-row { grid-template-columns: 1fr; }
}
</style>
