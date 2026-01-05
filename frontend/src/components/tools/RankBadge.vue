<script setup lang="ts">
const props = defineProps<{
  rank: number
}>()

// 獲取排名顯示文字
function getRankLabel(rank: number): string {
  if (rank === 1) return '🥇'
  if (rank === 2) return '🥈'
  if (rank === 3) return '🥉'
  return `#${rank}`
}

// 獲取排名樣式類別
function getRankClass(rank: number): string {
  if (rank === 1) return 'gold'
  if (rank === 2) return 'silver'
  if (rank === 3) return 'bronze'
  return 'other'
}
</script>

<template>
  <span class="rank-badge" :class="getRankClass(rank)" :title="`第 ${rank} 名`">
    {{ getRankLabel(rank) }}
  </span>
</template>

<style scoped>
.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  font-weight: bold;
  min-width: 32px;
  height: 32px;
  border-radius: 50%;
  padding: 0 4px;
}

.rank-badge.gold {
  background: linear-gradient(135deg, #ffd700 0%, #ffb300 100%);
  color: #5d4500;
  box-shadow: 0 2px 8px rgba(255, 215, 0, 0.4);
  font-size: 1.3rem;
}

.rank-badge.silver {
  background: linear-gradient(135deg, #e8e8e8 0%, #b8b8b8 100%);
  color: #444;
  box-shadow: 0 2px 8px rgba(192, 192, 192, 0.4);
  font-size: 1.3rem;
}

.rank-badge.bronze {
  background: linear-gradient(135deg, #cd7f32 0%, #a86428 100%);
  color: #fff;
  box-shadow: 0 2px 8px rgba(205, 127, 50, 0.4);
  font-size: 1.3rem;
}

.rank-badge.other {
  background: linear-gradient(135deg, var(--primary-color) 0%, #3a7bc8 100%);
  color: white;
  font-size: 0.85rem;
}
</style>
