<template>
  <div class="home-view">
    <el-card>
      <template #header>
        <span class="title">欢迎使用 MMS 系统</span>
      </template>

      <el-empty v-if="!authStore.currentUser" description="加载中..."></el-empty>

      <div v-else>
        <!-- 用户信息卡片 -->
        <el-row :gutter="20" style="margin-bottom: 30px">
          <el-col :span="12">
            <el-card shadow="hover">
              <div style="text-align: center">
                <h3>用户信息</h3>
                <div style="margin: 20px 0">
                  <p><strong>用户名:</strong> {{ authStore.currentUser.username }}</p>
                  <p><strong>邮箱:</strong> {{ authStore.currentUser.email }}</p>
                  <p><strong>全名:</strong> {{ authStore.currentUser.full_name || '未填写' }}</p>
                  <p>
                    <strong>角色:</strong>
                    <el-tag :type="roleTagType">{{ roleLabel }}</el-tag>
                  </p>
                  <p>
                    <strong>状态:</strong>
                    <el-tag :type="authStore.currentUser.is_active ? 'success' : 'danger'">
                      {{ authStore.currentUser.is_active ? '活跃' : '停用' }}
                    </el-tag>
                  </p>
                </div>
              </div>
            </el-card>
          </el-col>

          <el-col :span="12">
            <el-card shadow="hover">
              <div style="text-align: center">
                <h3>系统说明</h3>
                <div style="margin: 20px 0; text-align: left">
                  <el-alert
                    title="三个角色的权限"
                    type="info"
                    :closable="false"
                    style="margin-bottom: 15px"
                  />

                  <p><strong>管理员 (Admin):</strong></p>
                  <p>可以管理所有用户、组织和项目，拥有系统的最高权限。</p>

                  <p style="margin-top: 10px"><strong>编辑者 (Author):</strong></p>
                  <p>可以创建和编辑模型、组织和项目，但不能管理其他用户。</p>

                  <p style="margin-top: 10px"><strong>读者 (Reader):</strong></p>
                  <p>只能查看和评论，不能创建或编辑任何内容。</p>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 快速操作 -->
        <el-card v-if="authStore.isAuthor || authStore.isAdmin" shadow="hover">
          <template #header>
            <span class="title">快速操作</span>
          </template>

          <el-button-group>
            <el-button type="primary" @click="$router.push('/dashboard/organizations')">
              创建组织
            </el-button>
            <el-button type="primary" @click="$router.push('/dashboard/projects')">创建项目</el-button>
            <el-button type="primary" @click="$router.push('/dashboard/models')">上传模型</el-button>
          </el-button-group>
        </el-card>

        <!-- Admin 系统管理快捷 -->
        <el-card v-if="authStore.isAdmin" shadow="hover" style="margin-top: 20px">
          <template #header>
            <span class="title">系统管理</span>
          </template>

          <el-button-group>
            <el-button type="danger" @click="$router.push('/dashboard/admin/users')">用户管理</el-button>
            <el-button type="danger" @click="$router.push('/dashboard/admin/permissions')">权限管理</el-button>
            <el-button type="danger" @click="$router.push('/dashboard/admin/settings')">系统设置</el-button>
          </el-button-group>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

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
</script>

<style scoped>
.home-view {
  width: 100%;
}

.title {
  font-size: 18px;
  font-weight: bold;
}

:deep(.el-button-group) {
  display: flex;
  gap: 10px;
}
</style>