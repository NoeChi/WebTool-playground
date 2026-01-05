<script setup lang="ts">
import type { Tool } from '@/stores/tools'

const props = defineProps<{
  tool: Tool
  highlighted?: boolean
}>()

const emit = defineEmits<{
  click: []
}>()

function handleClick() {
  emit('click')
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
    :class="{ highlighted: highlighted, 'has-rank': tool.rank && tool.rank <= 5 }"
    @click="handleClick"
  >
    <!-- 排名徽章 -->
    <div v-if="tool.rank && tool.rank <= 5" class="rank-badge" :class="`rank-${tool.rank}`">
      <span class="rank-icon">{{ getRankIcon(tool.rank) }}</span>
      <span class="rank-number">#{{ tool.rank }}</span>
    </div>

    <header class="card-header">
      <h3 class="tool-name">{{ tool.name }}</h3>
      <span class="uploader">by {{ tool.uploader.username }}</span>
    </header>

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
  overflow: hidden;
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

.tool-card.has-rank {
  border-left: 4px solid var(--warning-color);
}

.rank-badge {
  position: absolute;
  top: -4px;
  right: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 10px 4px;
  border-radius: 0 0 12px 12px;
  font-weight: bold;
  color: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
  animation: badgeSlideIn 0.4s ease-out;
  z-index: 10;
}

@keyframes badgeSlideIn {
  from {
    transform: translateY(-20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.rank-icon {
  font-size: 1.4rem;
  line-height: 1;
  filter: drop-shadow(0 1px 2px rgba(0,0,0,0.3));
}

.rank-number {
  font-size: 0.7rem;
  opacity: 0.9;
  margin-top: 2px;
}

.rank-badge.rank-1 {
  background: linear-gradient(180deg, #ffd700 0%, #f9a825 50%, #ff8f00 100%);
  box-shadow: 0 4px 16px rgba(255, 215, 0, 0.5);
}

.rank-badge.rank-1 .rank-icon {
  animation: trophyBounce 2s ease-in-out infinite;
}

@keyframes trophyBounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}

.rank-badge.rank-2 {
  background: linear-gradient(180deg, #e8e8e8 0%, #b0b0b0 50%, #909090 100%);
  box-shadow: 0 4px 12px rgba(160, 160, 160, 0.5);
}

.rank-badge.rank-3 {
  background: linear-gradient(180deg, #d4a574 0%, #cd7f32 50%, #a0522d 100%);
  box-shadow: 0 4px 12px rgba(205, 127, 50, 0.5);
}

.rank-badge.rank-4 {
  background: linear-gradient(180deg, #667eea 0%, #5a67d8 50%, #4c51bf 100%);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.rank-badge.rank-5 {
  background: linear-gradient(180deg, #48bb78 0%, #38a169 50%, #2f855a 100%);
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.4);
}

.card-header {
  margin-bottom: 0.75rem;
}

.tool-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.25rem;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.uploader {
  font-size: 0.85rem;
  color: var(--secondary-color);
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
