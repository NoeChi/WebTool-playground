<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import ErrorMessage from '@/components/common/ErrorMessage.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const error = ref('')
const loading = ref(false)

// 密碼驗證
const passwordValidation = computed(() => {
  const pwd = password.value
  return {
    minLength: pwd.length >= 8,
    hasUpper: /[A-Z]/.test(pwd),
    hasLower: /[a-z]/.test(pwd),
    hasNumber: /\d/.test(pwd)
  }
})

const isPasswordValid = computed(() => {
  const v = passwordValidation.value
  return v.minLength && v.hasUpper && v.hasLower && v.hasNumber
})

const passwordsMatch = computed(() => {
  return password.value === confirmPassword.value
})

const canSubmit = computed(() => {
  return (
    username.value.length >= 3 &&
    isPasswordValid.value &&
    passwordsMatch.value &&
    !loading.value
  )
})

async function handleSubmit() {
  if (!canSubmit.value) return

  error.value = ''
  loading.value = true

  try {
    await authStore.register(username.value, password.value)
    router.push('/gallery')
  } catch (e: unknown) {
    if (e instanceof Error) {
      error.value = e.message
    } else {
      error.value = '註冊失敗，請稍後再試'
    }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="register-page">
    <div class="register-card">
      <h1 class="title">建立帳號</h1>
      <p class="subtitle">加入我們，開始分享您喜愛的網頁工具</p>

      <ErrorMessage v-if="error" :message="error" @dismiss="error = ''" dismissible />

      <form @submit.prevent="handleSubmit" class="register-form">
        <div class="form-group">
          <label for="username">帳號</label>
          <input
            id="username"
            v-model="username"
            type="text"
            placeholder="3-50 字元，僅允許英數字和底線"
            required
            minlength="3"
            maxlength="50"
            pattern="[a-zA-Z0-9_]+"
            autocomplete="username"
          />
          <small v-if="username && username.length < 3" class="hint error">
            帳號須至少 3 個字元
          </small>
        </div>

        <div class="form-group">
          <label for="password">密碼</label>
          <input
            id="password"
            v-model="password"
            type="password"
            placeholder="請輸入密碼"
            required
            autocomplete="new-password"
          />
          <div v-if="password" class="password-requirements">
            <span :class="{ valid: passwordValidation.minLength }">
              {{ passwordValidation.minLength ? '✓' : '✗' }} 至少 8 個字元
            </span>
            <span :class="{ valid: passwordValidation.hasUpper }">
              {{ passwordValidation.hasUpper ? '✓' : '✗' }} 包含大寫字母
            </span>
            <span :class="{ valid: passwordValidation.hasLower }">
              {{ passwordValidation.hasLower ? '✓' : '✗' }} 包含小寫字母
            </span>
            <span :class="{ valid: passwordValidation.hasNumber }">
              {{ passwordValidation.hasNumber ? '✓' : '✗' }} 包含數字
            </span>
          </div>
        </div>

        <div class="form-group">
          <label for="confirmPassword">確認密碼</label>
          <input
            id="confirmPassword"
            v-model="confirmPassword"
            type="password"
            placeholder="請再次輸入密碼"
            required
            autocomplete="new-password"
          />
          <small v-if="confirmPassword && !passwordsMatch" class="hint error">
            密碼不一致
          </small>
        </div>

        <button type="submit" class="submit-btn" :disabled="!canSubmit">
          <LoadingSpinner v-if="loading" size="small" />
          <span v-else>註冊</span>
        </button>
      </form>

      <p class="login-link">
        已經有帳號？
        <RouterLink to="/login">立即登入</RouterLink>
      </p>
    </div>
  </div>
</template>

<style scoped>
.register-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 180px);
}

.register-card {
  background: white;
  padding: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 450px;
}

.title {
  font-size: 1.75rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
  text-align: center;
}

.subtitle {
  color: var(--secondary-color);
  text-align: center;
  margin-bottom: 2rem;
}

.register-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-weight: 500;
  color: var(--dark-color);
}

.form-group input {
  padding: 0.75rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.2s;
}

.form-group input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.hint {
  font-size: 0.85rem;
  color: var(--secondary-color);
}

.hint.error {
  color: var(--danger-color);
}

.password-requirements {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1rem;
  font-size: 0.85rem;
  color: var(--danger-color);
}

.password-requirements .valid {
  color: var(--success-color);
}

.submit-btn {
  background-color: var(--primary-color);
  color: white;
  border: none;
  padding: 0.875rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 48px;
}

.submit-btn:hover:not(:disabled) {
  background-color: #3a7bc8;
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.login-link {
  text-align: center;
  margin-top: 1.5rem;
  color: var(--secondary-color);
}

.login-link a {
  color: var(--primary-color);
  text-decoration: none;
  font-weight: 500;
}

.login-link a:hover {
  text-decoration: underline;
}
</style>
