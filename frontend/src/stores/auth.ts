import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

// 使用者資訊類型
export interface User {
  id: number
  username: string
}

// 認證回應類型
interface AuthResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export const useAuthStore = defineStore('auth', () => {
  // 狀態
  const accessToken = ref<string | null>(localStorage.getItem('accessToken'))
  const refreshToken = ref<string | null>(localStorage.getItem('refreshToken'))
  const user = ref<User | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 計算屬性
  const isAuthenticated = computed(() => !!accessToken.value)

  // 初始化：從 localStorage 載入使用者資訊
  function initializeFromStorage() {
    const storedUser = localStorage.getItem('user')
    if (storedUser) {
      try {
        user.value = JSON.parse(storedUser)
      } catch {
        // 無效的 JSON，清除
        localStorage.removeItem('user')
      }
    }
  }

  // 儲存認證資訊
  function saveAuth(response: AuthResponse) {
    accessToken.value = response.access_token
    refreshToken.value = response.refresh_token
    user.value = response.user

    localStorage.setItem('accessToken', response.access_token)
    localStorage.setItem('refreshToken', response.refresh_token)
    localStorage.setItem('user', JSON.stringify(response.user))
  }

  // 清除認證資訊
  function clearAuth() {
    accessToken.value = null
    refreshToken.value = null
    user.value = null

    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('user')
  }

  // 登入
  async function login(username: string, password: string): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const response = await api.post<AuthResponse>('/auth/login', {
        username,
        password
      })
      saveAuth(response.data)
    } catch (e) {
      error.value = '登入失敗，請檢查帳號密碼'
      throw e
    } finally {
      loading.value = false
    }
  }

  // 註冊
  async function register(username: string, password: string): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const response = await api.post<AuthResponse>('/auth/register', {
        username,
        password
      })
      saveAuth(response.data)
    } catch (e) {
      error.value = '註冊失敗'
      throw e
    } finally {
      loading.value = false
    }
  }

  // 登出
  async function logout(): Promise<void> {
    try {
      await api.post('/auth/logout')
    } catch {
      // 忽略錯誤，仍然清除本地狀態
    } finally {
      clearAuth()
    }
  }

  // 重整 Token
  async function refresh(): Promise<void> {
    if (!refreshToken.value) {
      throw new Error('沒有 refresh token')
    }

    try {
      const response = await api.post<AuthResponse>('/auth/refresh', {
        refresh_token: refreshToken.value
      })
      saveAuth(response.data)
    } catch (e) {
      clearAuth()
      throw e
    }
  }

  // 初始化
  initializeFromStorage()

  return {
    // 狀態
    accessToken,
    refreshToken,
    user,
    loading,
    error,
    // 計算屬性
    isAuthenticated,
    // 動作
    login,
    register,
    logout,
    refresh
  }
})
