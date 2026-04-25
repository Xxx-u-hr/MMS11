<template>
  <div class="dashboard-container">
    <!-- 顶部导航 -->
    <el-header class="top-header">
      <div class="header-content">
        <h1>MMS Dashboard</h1>
        <div class="user-info">
          <span>{{ authStore.currentUser?.username }}</span>
          <el-tag :type="roleTagType" style="margin-left: 10px">{{ roleLabel }}</el-tag>
          <el-dropdown style="margin-left: 20px">
            <span>
              <el-icon class="is-icon"><CircleClose /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item icon="User" @click="goToProfile">个人资料</el-dropdown-item>
                <el-dropdown-item icon="Logout" @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>

    <!-- 侧边栏 -->
    <el-container class="main-container">
      <el-aside width="200px" class="sidebar">
        <el-menu :router="true" :default-active="activeMenu">
          <!-- 所有用户都可见 -->
          <el-menu-item index="/dashboard/home">
            <el-icon><House /></el-icon>
            <span>首页</span>
          </el-menu-item>

          <!-- Author 及以上 -->
          <el-menu-item v-if="authStore.isAuthor || authStore.isAdmin" index="/dashboard/organizations">
            <el-icon><OfficeBuilding /></el-icon>
            <span>组织</span>
          </el-menu-item>

          <!-- Author 及以上 -->
          <el-menu-item v-if="authStore.isAuthor || authStore.isAdmin" index="/dashboard/projects">
            <el-icon><FolderOpened /></el-icon>
            <span>项目</span>
          </el-menu-item>

          <!-- Author 及以上 -->
          <el-menu-item v-if="authStore.isAuthor || authStore.isAdmin" index="/dashboard/models">
            <el-icon><Box /></el-icon>
            <span>模型</span>
          </el-menu-item>

          <!-- Admin 专用 -->
          <el-divider v-if="authStore.isAdmin" />
          <el-sub-menu v-if="authStore.isAdmin" index="admin">
            <template #title>
              <el-icon><Setting /></el-icon>
              <span>系统管理</span>
            </template>
            <el-menu-item index="/dashboard/admin/users">用户管理</el-menu-item>
            <el-menu-item index="/dashboard/admin/permissions">权限管理</el-menu-item>
            <el-menu-item index="/dashboard/admin/settings">系统设置</el-menu-item>
          </el-sub-menu>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <router-view></router-view>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  House,
  OfficeBuilding,
  FolderOpened,
  Box,
  Setting,
  CircleClose,
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const activeMenu = ref(route.path)

const roleLabel = computed(() => {
  switch (authStore.currentUser?.role) {
    case 'admin':
      return '系统管理员'
    case 'author':
      return '编辑者'
    case 'reader':
      return '读者'
    default:
      return '未知'
  }
})

const roleTagType = computed(() => {
  switch (authStore.currentUser?.role) {
    case 'admin':
      return 'danger'
    case 'author':
      return 'warning'
    case 'reader':
      return 'success'
    default:
      return 'info'
  }
})

const handleLogout = () => {
  ElMessageBox.confirm('确定退出登录吗?', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      authStore.logout()
      router.push('/login')
      ElMessage.success('已退出登录')
    })
    .catch(() => {})
}

const goToProfile = () => {
  router.push(`/dashboard/profile/${authStore.currentUser?.id}`)
}
</script>

<style scoped>
.dashboard-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.top-header {
  background-color: #fff;
  border-bottom: 1px solid #e0e0e0;
  padding: 0 20px;
  display: flex;
  align-items: center;
}

.header-content {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h1 {
  margin: 0;
  font-size: 24px;
  color: #333;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.main-container {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  background-color: #f5f5f5;
  border-right: 1px solid #e0e0e0;
  overflow-y: auto;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  background-color: #fafafa;
  padding: 20px;
}

:deep(.el-menu) {
  border-right: none;
}
</style>