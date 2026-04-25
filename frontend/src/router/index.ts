import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  // 认证相关
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { requiresAuth: false },
  },

  // 仪表板
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
    meta: { requiresAuth: true },
    children: [
      // 首页
      {
        path: 'home',
        name: 'Home',
        component: () => import('@/views/HomeView.vue'),
        meta: { requiresAuth: true },
      },

      // 组织模块（Author+）
      {
        path: 'organizations',
        name: 'Organizations',
        component: () => import('@/views/OrganizationsView.vue'),
        meta: { requiresAuth: true, requiredRole: ['author', 'admin'] },
      },

      // 项目模块（Author+）
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('@/views/ProjectsView.vue'),
        meta: { requiresAuth: true, requiredRole: ['author', 'admin'] },
      },

      // 模型模块（Author+）
      {
        path: 'models',
        name: 'Models',
        component: () => import('@/views/ModelsView.vue'),
        meta: { requiresAuth: true, requiredRole: ['author', 'admin'] },
      },

      // 个人资料
      {
        path: 'profile/:id',
        name: 'UserProfile',
        component: () => import('@/views/ProfileView.vue'),
        meta: { requiresAuth: true },
      },

      // Admin模块
      {
        path: 'admin/users',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagementView.vue'),
        meta: { requiresAuth: true, requiredRole: ['admin'] },
      },
      {
        path: 'admin/permissions',
        name: 'PermissionManagement',
        component: () => import('@/views/admin/PermissionManagementView.vue'),
        meta: { requiresAuth: true, requiredRole: ['admin'] },
      },
      {
        path: 'admin/settings',
        name: 'SystemSettings',
        component: () => import('@/views/admin/SettingsView.vue'),
        meta: { requiresAuth: true, requiredRole: ['admin'] },
      },
    ],
  },

  // 根路径重定向
  {
    path: '/',
    redirect: '/dashboard/home',
  },

  // 404
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFoundView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const token = localStorage.getItem('access_token')

  console.log('Route guard check:', {
    path: to.path,
    requiresAuth: to.meta.requiresAuth,
    hasToken: !!token,
    isAuthenticated: authStore.isAuthenticated,
  })

  // 检查是否需要认证
  if (to.meta.requiresAuth) {
    if (!token || !authStore.isAuthenticated) {
      console.log('Redirecting to login - no auth')
      next('/login')
      return
    }

    // 检查角色权限
    const requiredRoles = to.meta.requiredRole as string[] | undefined
    if (requiredRoles) {
      const userRole = authStore.currentUser?.role
      console.log('Role check:', { required: requiredRoles, current: userRole })

      if (!userRole || !requiredRoles.includes(userRole)) {
        console.log('Redirecting - insufficient permissions')
        next('/dashboard/home')
        return
      }
    }
  }

  // 已登录用户不能访问登录页
  if (to.path === '/login' && token && authStore.isAuthenticated) {
    console.log('Redirecting - already authenticated')
    next('/dashboard/home')
    return
  }

  console.log('Allowing navigation to:', to.path)
  next()
})

export default router