import { defineStore } from 'pinia'
import { ref } from 'vue'
import api, { getErrorMessage } from '@/services/api'

// 工具類型
export interface Tool {
  id: number
  url: string
  name: string
  description: string
  uploader: {
    id: number
    username: string
  }
  total_clicks: number
  monthly_clicks: number
  total_likes: number
  user_liked: boolean
  created_at: string
  updated_at: string
  rank?: number
}

// 工具列表回應
interface ToolListResponse {
  items: Tool[]
  total: number
  page: number
  page_size: number
  pages: number
}

// 建立工具請求
interface CreateToolRequest {
  url: string
  name: string
  description: string
}

export const useToolsStore = defineStore('tools', () => {
  // 狀態
  const tools = ref<Tool[]>([])
  const currentTool = ref<Tool | null>(null)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)
  const pages = ref(1)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 取得工具列表
  async function fetchTools(params?: {
    page?: number
    pageSize?: number
    sortBy?: string
    order?: string
  }) {
    loading.value = true
    error.value = null

    try {
      const response = await api.get<ToolListResponse>('/tools', {
        params: {
          page: params?.page || 1,
          page_size: params?.pageSize || 20,
          sort_by: params?.sortBy || 'created_at',
          order: params?.order || 'desc'
        }
      })

      tools.value = response.data.items
      total.value = response.data.total
      page.value = response.data.page
      pageSize.value = response.data.page_size
      pages.value = response.data.pages
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 取得單一工具
  async function fetchTool(toolId: number) {
    loading.value = true
    error.value = null

    try {
      const response = await api.get<Tool>(`/tools/${toolId}`)
      currentTool.value = response.data
      return response.data
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 建立工具
  async function createTool(data: CreateToolRequest): Promise<Tool> {
    loading.value = true
    error.value = null

    try {
      const response = await api.post<Tool>('/tools', data)
      // 將新工具加入列表開頭
      tools.value.unshift(response.data)
      total.value += 1
      return response.data
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 更新工具
  async function updateTool(
    toolId: number,
    data: { name?: string; description?: string }
  ): Promise<Tool> {
    loading.value = true
    error.value = null

    try {
      const response = await api.put<Tool>(`/tools/${toolId}`, data)
      // 更新列表中的工具
      const index = tools.value.findIndex(t => t.id === toolId)
      if (index !== -1) {
        tools.value[index] = response.data
      }
      if (currentTool.value?.id === toolId) {
        currentTool.value = response.data
      }
      return response.data
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 刪除工具
  async function deleteTool(toolId: number): Promise<void> {
    loading.value = true
    error.value = null

    try {
      await api.delete(`/tools/${toolId}`)
      // 從列表中移除
      tools.value = tools.value.filter(t => t.id !== toolId)
      total.value -= 1
      if (currentTool.value?.id === toolId) {
        currentTool.value = null
      }
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 記錄點擊
  async function recordClick(toolId: number): Promise<void> {
    try {
      await api.post(`/tools/${toolId}/click`)
      // 更新本地點擊數
      const tool = tools.value.find(t => t.id === toolId)
      if (tool) {
        tool.total_clicks += 1
        tool.monthly_clicks += 1
      }
    } catch {
      // 靜默失敗，不影響用戶體驗
    }
  }

  // 按讚/取消按讚
  async function toggleLike(toolId: number): Promise<boolean> {
    try {
      const response = await api.post<{
        success: boolean
        liked: boolean
        total_likes: number
      }>(`/tools/${toolId}/like`)
      
      // 更新本地按讚狀態
      const updateToolLike = (tool: Tool | null) => {
        if (tool && tool.id === toolId) {
          tool.user_liked = response.data.liked
          tool.total_likes = response.data.total_likes
        }
      }
      
      tools.value.forEach(t => updateToolLike(t))
      myTools.value.forEach(t => updateToolLike(t))
      updateToolLike(currentTool.value)
      
      return response.data.liked
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    }
  }

  // 取得我的工具列表
  const myTools = ref<Tool[]>([])
  const myToolsTotal = ref(0)
  const myToolsPage = ref(1)
  const myToolsPages = ref(1)

  async function fetchMyTools(params?: { page?: number; pageSize?: number }) {
    loading.value = true
    error.value = null

    try {
      const response = await api.get<ToolListResponse>('/tools/user/me', {
        params: {
          page: params?.page || 1,
          page_size: params?.pageSize || 20
        }
      })

      myTools.value = response.data.items
      myToolsTotal.value = response.data.total
      myToolsPage.value = response.data.page
      myToolsPages.value = response.data.pages
    } catch (e) {
      error.value = getErrorMessage(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  return {
    // 狀態
    tools,
    currentTool,
    total,
    page,
    pageSize,
    pages,
    loading,
    error,
    myTools,
    myToolsTotal,
    myToolsPage,
    myToolsPages,
    // 動作
    fetchTools,
    fetchTool,
    createTool,
    updateTool,
    deleteTool,
    recordClick,
    toggleLike,
    fetchMyTools
  }
})
