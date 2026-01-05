<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const isAuthenticated = computed(() => authStore.isAuthenticated)
const username = computed(() => authStore.user?.username || '')

async function handleLogout() {
  await authStore.logout()
  router.push('/login')
}
</script>

<template>
  <nav class="navbar">
    <div class="navbar-container">
      <RouterLink to="/" class="navbar-brand"> 🔧 網頁工具分享平台 </RouterLink>

      <div class="navbar-menu">
        <RouterLink to="/gallery" class="nav-link">工具畫廊</RouterLink>

        <template v-if="isAuthenticated">
          <RouterLink to="/upload" class="nav-link">上傳工具</RouterLink>
          <RouterLink to="/my-tools" class="nav-link">我的工具</RouterLink>

          <div class="user-menu">
            <span class="username">{{ username }}</span>
            <button class="logout-btn" @click="handleLogout">登出</button>
          </div>
        </template>

        <template v-else>
          <RouterLink to="/login" class="nav-link">登入</RouterLink>
          <RouterLink to="/register" class="nav-link btn-primary">註冊</RouterLink>
        </template>
      </div>
    </div>
  </nav>
</template>

<style scoped>
.navbar {
  background-color: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0 2rem;
}

.navbar-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
}

.navbar-brand {
  font-size: 1.25rem;
  font-weight: bold;
  color: var(--dark-color);
  text-decoration: none;
}

.navbar-menu {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.nav-link {
  color: var(--secondary-color);
  text-decoration: none;
  font-size: 0.95rem;
  transition: color 0.2s;
}

.nav-link:hover {
  color: var(--primary-color);
}

.nav-link.router-link-active {
  color: var(--primary-color);
  font-weight: 500;
}

.nav-link.btn-primary {
  background-color: var(--primary-color);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 6px;
}

.nav-link.btn-primary:hover {
  background-color: #3a7bc8;
  color: white;
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.username {
  color: var(--dark-color);
  font-weight: 500;
}

.logout-btn {
  background: none;
  border: 1px solid var(--secondary-color);
  color: var(--secondary-color);
  padding: 0.4rem 0.8rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.2s;
}

.logout-btn:hover {
  background-color: var(--danger-color);
  border-color: var(--danger-color);
  color: white;
}
</style>
