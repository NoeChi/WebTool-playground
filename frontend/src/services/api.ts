import axios, { type AxiosInstance, type AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/auth'

// 建立 Axios 實例
const api: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 請求攔截器：自動附加 Token
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const authStore = useAuthStore()
    const token = authStore.accessToken

    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }

    return config
  },
  (error: AxiosError) => {
    return Promise.reject(error)
  }
)

// 回應攔截器：處理認證錯誤
api.interceptors.response.use(
  response => response,
  async (error: AxiosError) => {
    const authStore = useAuthStore()
    const originalRequest = error.config

    // 401 錯誤且有 refresh token 時嘗試重整
    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest.headers._retry &&
      authStore.refreshToken
    ) {
      originalRequest.headers._retry = true

      try {
        await authStore.refresh()
        // 重試原始請求
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${authStore.accessToken}`
        }
        return api(originalRequest)
      } catch (refreshError) {
        // 重整失敗，登出
        authStore.logout()
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }

    return Promise.reject(error)
  }
)

export default api

// API 類型定義
export interface ApiError {
  error_code: string
  message: string
  details?: Record<string, unknown>
}

// 通用錯誤處理
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const apiError = error.response?.data as ApiError | undefined
    if (apiError?.message) {
      return apiError.message
    }
    if (error.response?.status === 500) {
      return '伺服器發生錯誤，請稍後再試'
    }
    if (error.code === 'ECONNABORTED') {
      return '請求逾時，請檢查網路連線'
    }
    if (!error.response) {
      return '無法連線到伺服器，請檢查網路連線'
    }
  }
  return '發生未知錯誤'
}
