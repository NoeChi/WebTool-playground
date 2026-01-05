<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  currentPage: number
  totalPages: number
}>()

const emit = defineEmits<{
  change: [page: number]
}>()

// 計算顯示的頁碼
const visiblePages = computed(() => {
  const pages: (number | string)[] = []
  const current = props.currentPage
  const total = props.totalPages

  if (total <= 7) {
    // 總頁數小於等於 7，全部顯示
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else {
    // 永遠顯示第一頁
    pages.push(1)

    if (current > 3) {
      pages.push('...')
    }

    // 當前頁附近的頁碼
    const start = Math.max(2, current - 1)
    const end = Math.min(total - 1, current + 1)

    for (let i = start; i <= end; i++) {
      pages.push(i)
    }

    if (current < total - 2) {
      pages.push('...')
    }

    // 永遠顯示最後一頁
    pages.push(total)
  }

  return pages
})

function goToPage(page: number | string) {
  if (typeof page === 'number' && page !== props.currentPage) {
    emit('change', page)
  }
}

function goToPrev() {
  if (props.currentPage > 1) {
    emit('change', props.currentPage - 1)
  }
}

function goToNext() {
  if (props.currentPage < props.totalPages) {
    emit('change', props.currentPage + 1)
  }
}
</script>

<template>
  <nav class="pagination" aria-label="分頁導航">
    <button
      class="page-btn prev"
      :disabled="currentPage === 1"
      @click="goToPrev"
      aria-label="上一頁"
    >
      ←
    </button>

    <button
      v-for="(page, index) in visiblePages"
      :key="index"
      class="page-btn"
      :class="{ active: page === currentPage, ellipsis: page === '...' }"
      :disabled="page === '...'"
      @click="goToPage(page)"
    >
      {{ page }}
    </button>

    <button
      class="page-btn next"
      :disabled="currentPage === totalPages"
      @click="goToNext"
      aria-label="下一頁"
    >
      →
    </button>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 0;
}

.page-btn {
  min-width: 40px;
  height: 40px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 8px;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s;
}

.page-btn:hover:not(:disabled):not(.ellipsis) {
  background-color: var(--light-color);
  border-color: var(--primary-color);
}

.page-btn.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-btn.ellipsis {
  border: none;
  background: none;
}

.page-btn.prev,
.page-btn.next {
  font-size: 1.2rem;
}
</style>
