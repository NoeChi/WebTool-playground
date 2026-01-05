import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// 定義路由
const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'home',
    redirect: '/gallery'
  },
  {
    path: '/gallery',
    name: 'gallery',
    component: () => import('@/pages/GalleryPage.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/pages/LoginPage.vue'),
    meta: { requiresAuth: false, guestOnly: true }
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/pages/RegisterPage.vue'),
    meta: { requiresAuth: false, guestOnly: true }
  },
  {
    path: '/upload',
    name: 'upload',
    component: () => import('@/pages/UploadPage.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/my-tools',
    name: 'my-tools',
    component: () => import('@/pages/MyToolsPage.vue'),
    meta: { requiresAuth: true }
  }
]

// 建立路由器
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守衛
router.beforeEach((to, _from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated

  // 需要認證的頁面
  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  // 僅限訪客的頁面（已登入時重導向）
  if (to.meta.guestOnly && isAuthenticated) {
    next({ name: 'gallery' })
    return
  }

  next()
})

export default router
