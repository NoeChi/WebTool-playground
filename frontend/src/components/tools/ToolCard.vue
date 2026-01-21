<script setup lang="ts">
import type { Tool } from '@/stores/tools'
import { useToolsStore } from '@/stores/tools'
import { useAuthStore } from '@/stores/auth'
import { ref } from 'vue'

const props = defineProps<{
  tool: Tool
  highlighted?: boolean
}>()

const emit = defineEmits<{
  click: []
}>()

const toolsStore = useToolsStore()
const authStore = useAuthStore()
const isLiking = ref(false)

function handleClick() {
  emit('click')
}

async function handleLike(event: Event) {
  event.stopPropagation()
  
  if (!authStore.isAuthenticated) {
    // 可以在這裡顯示提示或跳轉到登入頁面
    return
  }
  
  if (isLiking.value) return
  
  isLiking.value = true
  try {
    await toolsStore.toggleLike(props.tool.id)
  } finally {
    isLiking.value = false
  }
}

// 格式化日期
function formatDate(dateString: string): string {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-TW', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

// 格式化數字
function formatNumber(num: number): string {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '萬'
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num.toString()
}

// 獲取排名圖示
function getRankIcon(rank: number): string {
  const icons: Record<number, string> = {
    1: '🏆',
    2: '🥈',
    3: '🥉',
    4: '⭐',
    5: '✨'
  }
  return icons[rank] || '🔥'
}
</script>

<template>
  <article
    class="tool-card"
    :class="{ highlighted: highlighted }"
    @click="handleClick"
  >
    <!-- 頂部區域：排名徽章、工具名稱、按讚按鈕 -->
    <div class="card-top">
      <!-- 左側：排名徽章 -->
      <div class="top-left">
        <div v-if="tool.rank && tool.rank <= 5" class="rank-badge" :class="`rank-${tool.rank}`">
          <span class="rank-icon">{{ getRankIcon(tool.rank) }}</span>
          <span class="rank-number">#{{ tool.rank }}</span>
        </div>
      </div>

      <!-- 中間：工具名稱 -->
      <div class="top-center">
        <h3 class="tool-name">{{ tool.name }}</h3>
      </div>

      <!-- 右側佔位 -->
      <div class="top-right"></div>
    </div>

    <span class="uploader">by {{ tool.uploader.username }}</span>

    <p class="tool-description">{{ tool.description }}</p>

    <footer class="card-footer">
      <div class="stats">
        <span class="stat" title="總點擊">
          👆 {{ formatNumber(tool.total_clicks) }}
        </span>
        <span class="stat" title="本月點擊">
          📅 {{ formatNumber(tool.monthly_clicks) }}
        </span>
      </div>
      <time class="created-at" :datetime="tool.created_at">
        {{ formatDate(tool.created_at) }}
      </time>
    </footer>

    <div class="hover-overlay">
      <span class="open-text">點擊開啟 ↗</span>
    </div>

    <!-- 按讚按鈕放在最外層，確保可點擊 -->
    <button
      class="like-btn"
      :class="{ liked: tool.user_liked, disabled: !authStore.isAuthenticated }"
      :title="authStore.isAuthenticated ? (tool.user_liked ? '取消按讚' : '按讚') : '請先登入'"
      :disabled="isLiking"
      @click.stop="handleLike"
    >
      <span class="like-icon">{{ tool.user_liked ? '❤️' : '🤍' }}</span>
      <span class="like-count">{{ formatNumber(tool.total_likes) }}</span>
    </button>
  </article>
</template>

<style scoped>
.tool-card {
  position: relative;
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.2s;
  overflow: visible;
}

.tool-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.tool-card.highlighted {
  animation: highlight 1s ease-in-out 2;
  border: 2px solid var(--primary-color);
}

@keyframes highlight {
  0%,
  100% {
    background-color: white;
  }
  50% {
    background-color: #e3f2fd;
  }
}

/* 頂部區域佈局 */
.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  min-height: 36px;
  position: relative;
  z-index: 20;
}

.top-left {
  flex: 0 0 auto;
  min-width: 50px;
}

.top-center {
  flex: 1;
  text-align: center;
  padding: 0 0.5rem;
}

.top-right {
  flex: 0 0 auto;
  min-width: 50px;
  display: flex;
  justify-content: flex-end;
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 4px 10px;
  border-radius: 20px;
  font-weight: bold;
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  animation: badgeSlideIn 0.4s ease-out;
}

@keyframes badgeSlideIn {
  from {
    transform: translateX(-20px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.rank-icon {
  font-size: 1.1rem;
  line-height: 1;
  filter: drop-shadow(0 1px 2px rgba(0,0,0,0.3));
}

.rank-number {
  font-size: 0.75rem;
  font-weight: 700;
}

.rank-badge.rank-1 {
  background: linear-gradient(90deg, #ffd700 0%, #f9a825 50%, #ff8f00 100%);
  box-shadow: 0 2px 12px rgba(255, 215, 0, 0.5);
}

.rank-badge.rank-1 .rank-icon {
  animation: trophyBounce 2s ease-in-out infinite;
}

@keyframes trophyBounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}

.rank-badge.rank-2 {
  background: linear-gradient(90deg, #e8e8e8 0%, #b0b0b0 50%, #909090 100%);
  box-shadow: 0 2px 8px rgba(160, 160, 160, 0.5);
}

.rank-badge.rank-3 {
  background: linear-gradient(90deg, #d4a574 0%, #cd7f32 50%, #a0522d 100%);
  box-shadow: 0 2px 8px rgba(205, 127, 50, 0.5);
}

.rank-badge.rank-4 {
  background: linear-gradient(90deg, #667eea 0%, #5a67d8 50%, #4c51bf 100%);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.4);
}

.rank-badge.rank-5 {
  background: linear-gradient(90deg, #48bb78 0%, #38a169 50%, #2f855a 100%);
  box-shadow: 0 2px 8px rgba(72, 187, 120, 0.4);
}

.tool-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--dark-color);
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.uploader {
  display: block;
  font-size: 0.85rem;
  color: var(--secondary-color);
  text-align: center;
  margin-bottom: 0.75rem;
}

.tool-description {
  font-size: 0.95rem;
  color: var(--dark-color);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 1rem;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.85rem;
}

.stats {
  display: flex;
  gap: 1rem;
}

.stat {
  color: var(--secondary-color);
}

.like-btn {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.4rem 0.6rem;
  border: none;
  background: rgba(255, 255, 255, 0.95);
  cursor: pointer;
  border-radius: 20px;
  transition: all 0.2s;
  color: var(--secondary-color);
  font-size: 0.85rem;
  z-index: 100;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
}

.like-btn:hover:not(.disabled) {
  background: white;
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.like-btn.liked {
  color: #e91e63;
  background: #fff0f3;
}

.like-btn.liked:hover {
  background: #ffe0e6;
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.like-btn.liked .like-icon {
  animation: heartBeat 0.3s ease-in-out;
}

.like-btn.disabled {
  cursor: not-allowed;
  opacity: 0.7;
}

.like-btn:disabled {
  opacity: 0.5;
}

.like-icon {
  font-size: 1.1rem;
  line-height: 1;
}

.like-count {
  font-weight: 600;
  font-size: 0.8rem;
}

@keyframes heartBeat {
  0% { transform: scale(1); }
  50% { transform: scale(1.3); }
  100% { transform: scale(1); }
}

.created-at {
  color: var(--secondary-color);
}

.hover-overlay {
  position: absolute;
  inset: 0;
  background: rgba(74, 144, 217, 0.95);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
  z-index: 10;
  pointer-events: none;
  border-radius: 12px;
  overflow: hidden;
}

.tool-card:hover .hover-overlay {
  opacity: 1;
}

.open-text {
  color: white;
  font-size: 1.1rem;
  font-weight: 500;
}
</style>
