<template>
  <div class="dashboard">
    <el-container>
      <el-header class="header">
        <div class="header-content">
          <h1>MMS - 模型管理系统</h1>
          <div class="user-info">
            <span>{{ authStore.user?.full_name || authStore.user?.username }}</span>
            <el-tag>{{ authStore.user?.role }}</el-tag>
            <el-button type="danger" @click="logout">退出登录</el-button>
          </div>
        </div>
      </el-header>
      <el-container>
        <el-aside width="200px" class="aside">
          <el-menu :default-active="activeMenu" @select="handleMenuSelect">
            <el-menu-item index="1">
              <span>组织管理</span>
            </el-menu-item>
            <el-menu-item index="2">
              <span>项目管理</span>
            </el-menu-item>
            <el-menu-item index="3">
              <span>模型管理</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main class="main">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-card>
                <template #header>
                  <div class="card-header">
                    <span>欢迎使用 MMS</span>
                  </div>
                </template>
                <el-row :gutter="20">
                  <el-col :span="6">
                    <el-statistic title="用户角色" :value="authStore.user?.role" />
                  </el-col>
                  <el-col :span="6">
                    <el-statistic title="邮箱" :value="authStore.user?.email" />
                  </el-col>
                  <el-col :span="12">
                    <el-alert
                      title="系统说明"
                      type="info"
                      description="这是一个Model Management System框架，支持组织-项目-模型的层级管理、版本控制和分支管理"
                      :closable="false"
                    />
                  </el-col>
                </el-row>
              </el-card>
            </el-col>
          </el-row>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const activeMenu = ref('1')

const handleMenuSelect = (index: string) => {
  if (index === '1') router.push('/organizations')
  if (index === '2') router.push('/projects')
  if (index === '3') router.push('/models')
}

const logout = () => {
  authStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.dashboard {
  height: 100vh;
}

.header {
  background-color: #545c64;
  color: #fff;
  display: flex;
  align-items: center;
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.header-content h1 {
  margin: 0;
  font-size: 24px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.aside {
  background-color: #f5f7fa;
}

.main {
  background-color: #fff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>