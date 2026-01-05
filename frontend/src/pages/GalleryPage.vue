<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useToolsStore } from '@/stores/tools'
import ToolCard from '@/components/tools/ToolCard.vue'
import SortControls from '@/components/gallery/SortControls.vue'
import Pagination from '@/components/common/Pagination.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorMessage from '@/components/common/ErrorMessage.vue'

const route = useRoute()
const toolsStore = useToolsStore()

const sortBy = ref('created_at')
const order = ref('desc')
const currentPage = ref(1)
const highlightedToolId = ref<number | null>(null)

// 載入工具列表
async function loadTools() {
  try {
    await toolsStore.fetchTools({
      page: currentPage.value,
      sortBy: sortBy.value,
      order: order.value
    })
  } catch {
    // 錯誤已在 store 中處理
  }
}

// 處理排序變更
function handleSortChange(newSortBy: string, newOrder: string) {
  sortBy.value = newSortBy
  order.value = newOrder
  currentPage.value = 1
  loadTools()
}

// 處理分頁變更
function handlePageChange(page: number) {
  currentPage.value = page
  loadTools()
  // 滾動到頂部
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

// 處理工具點擊
async function handleToolClick(toolId: number, url: string) {
  // 記錄點擊
  await toolsStore.recordClick(toolId)
  // 開新分頁
  window.open(url, '_blank', 'noopener,noreferrer')
}

// 初始化
onMounted(() => {
  // 檢查是否有高亮工具
  const highlight = route.query.highlight
  if (highlight) {
    highlightedToolId.value = parseInt(highlight as string, 10)
    // 3 秒後取消高亮
    setTimeout(() => {
      highlightedToolId.value = null
    }, 3000)
  }
  loadTools()
})
</script>

<template>
  <div class="gallery-page">
    <header class="gallery-header">
      <h1>工具畫廊</h1>
      <p class="subtitle">探索社群分享的實用網頁工具</p>
    </header>

    <SortControls :sortBy="sortBy" :order="order" @change="handleSortChange" />

    <!-- 載入中 -->
    <div v-if="toolsStore.loading" class="loading-container">
      <LoadingSpinner size="large" text="載入中..." />
    </div>

    <!-- 錯誤訊息 -->
    <ErrorMessage
      v-else-if="toolsStore.error"
      :message="toolsStore.error"
      @dismiss="toolsStore.error = null"
      dismissible
    />

    <!-- 工具列表 -->
    <template v-else>
      <!-- 空狀態 -->
      <div v-if="toolsStore.tools.length === 0" class="empty-state">
        <p class="empty-icon">📭</p>
        <p class="empty-title">目前沒有工具</p>
        <p class="empty-desc">成為第一個分享工具的人吧！</p>
        <RouterLink to="/upload" class="upload-link">上傳工具</RouterLink>
      </div>

      <!-- 工具網格 -->
      <div v-else class="tools-grid">
        <ToolCard
          v-for="tool in toolsStore.tools"
          :key="tool.id"
          :tool="tool"
          :highlighted="tool.id === highlightedToolId"
          @click="handleToolClick(tool.id, tool.url)"
        />
      </div>

      <!-- 分頁 -->
      <Pagination
        v-if="toolsStore.pages > 1"
        :currentPage="toolsStore.page"
        :totalPages="toolsStore.pages"
        @change="handlePageChange"
      />
    </template>
  </div>
</template>

<style scoped>
.gallery-page {
  max-width: 1200px;
  margin: 0 auto;
}

.gallery-header {
  text-align: center;
  margin-bottom: 2rem;
}

.gallery-header h1 {
  font-size: 2rem;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
}

.subtitle {
  color: var(--secondary-color);
}

.loading-container {
  display: flex;
  justify-content: center;
  padding: 4rem 0;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
}

.empty-desc {
  color: var(--secondary-color);
  margin-bottom: 1.5rem;
}

.upload-link {
  display: inline-block;
  background-color: var(--primary-color);
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 500;
  transition: background-color 0.2s;
}

.upload-link:hover {
  background-color: #3a7bc8;
}

.tools-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}
</style>
