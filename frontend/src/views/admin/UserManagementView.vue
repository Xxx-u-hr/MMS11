<template>
  <div class="user-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">用户管理</span>
        </div>
      </template>

      <!-- 筛选条件 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6">
          <el-select v-model="filterRole" placeholder="按角色筛选" clearable @change="loadUsers">
            <el-option label="管理员" value="admin" />
            <el-option label="编辑者" value="author" />
            <el-option label="读者" value="reader" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input v-model="searchKey" placeholder="搜索用户名或邮箱" @input="loadUsers" />
        </el-col>
        <el-col :span="12" style="text-align: right">
          <el-button type="primary" @click="loadUsers">刷新</el-button>
        </el-col>
      </el-row>

      <!-- 统计信息 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6">
          <el-statistic title="用户总数" :value="stats.total_users || 0" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="活跃用户" :value="stats.active_users || 0" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="停用用户" :value="stats.inactive_users || 0" />
        </el-col>
      </el-row>

      <!-- 用户表格 -->
      <el-table :data="filteredUsers" stripe style="width: 100%; margin-bottom: 20px" v-loading="isLoading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="full_name" label="全名" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="getRoleTagType(row.role)">{{ getRoleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '活跃' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
            <el-button
              link
              :type="row.is_active ? 'danger' : 'success'"
              @click="toggleUserStatus(row)"
            >
              {{ row.is_active ? '停用' : '激活' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="totalUsers"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadUsers"
        @size-change="loadUsers"
      />
    </el-card>

    <!-- 编辑用户对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑用户" width="500px">
      <el-form v-if="editingUser" :model="editingUser" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="editingUser.username" disabled />
        </el-form-item>

        <el-form-item label="邮箱">
          <el-input v-model="editingUser.email" disabled />
        </el-form-item>

        <el-form-item label="全名">
          <el-input v-model="editingUser.full_name" />
        </el-form-item>

        <el-form-item label="角色">
          <el-select v-model="editingUser.role">
            <el-option label="管理员" value="admin" />
            <el-option label="编辑者" value="author" />
            <el-option label="读者" value="reader" />
          </el-select>
        </el-form-item>

        <el-form-item label="状态">
          <el-switch v-model="editingUser.is_active" active-text="活跃" inactive-text="停用" />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveUserChanges" :loading="isLoading">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'

interface User {
  id: number
  username: string
  email: string
  full_name?: string
  role: 'admin' | 'author' | 'reader'
  is_active: boolean
  created_at: string
}

const authStore = useAuthStore()
const users = ref<User[]>([])
const isLoading = ref(false)
const filterRole = ref('')
const searchKey = ref('')
const totalUsers = ref(0)
const editDialogVisible = ref(false)
const editingUser = ref<User | null>(null)

const stats = ref({
  total_users: 0,
  active_users: 0,
  inactive_users: 0,
})

const pagination = ref({
  page: 1,
  pageSize: 10,
})

const filteredUsers = computed(() => {
  let result = users.value

  if (searchKey.value) {
    const key = searchKey.value.toLowerCase()
    result = result.filter(
      (u) =>
        u.username.toLowerCase().includes(key) ||
        u.email.toLowerCase().includes(key) ||
        (u.full_name?.toLowerCase() || '').includes(key)
    )
  }

  return result
})

const getRoleLabel = (role: string) => {
  const labels: Record<string, string> = {
    admin: '管理员',
    author: '编辑者',
    reader: '读者',
  }
  return labels[role] || '未知'
}

const getRoleTagType = (role: string) => {
  const types: Record<string, string> = {
    admin: 'danger',
    author: 'warning',
    reader: 'success',
  }
  return types[role] || 'info'
}

const loadUsers = async () => {
  isLoading.value = true
  try {
    let userList: User[]

    if (filterRole.value) {
      userList = await authStore.getUsersByRole(
        filterRole.value as 'admin' | 'author' | 'reader',
        (pagination.value.page - 1) * pagination.value.pageSize,
        pagination.value.pageSize
      )
    } else {
      userList = await authStore.getAllUsers(
        (pagination.value.page - 1) * pagination.value.pageSize,
        pagination.value.pageSize
      )
    }

    users.value = userList
    totalUsers.value = userList.length

    // 获取统计信息
    const counts = await authStore.getUsersCount()
    stats.value = counts
  } catch (err) {
    ElMessage.error('加载用户失败')
    console.error(err)
  } finally {
    isLoading.value = false
  }
}

const openEditDialog = (user: User) => {
  editingUser.value = { ...user }
  editDialogVisible.value = true
}

const saveUserChanges = async () => {
  if (!editingUser.value) return

  isLoading.value = true
  try {
    await authStore.updateUser(editingUser.value.id, {
      role: editingUser.value.role,
      is_active: editingUser.value.is_active,
      full_name: editingUser.value.full_name,
    })

    ElMessage.success('用户信息已更新')
    editDialogVisible.value = false
    await loadUsers()
  } catch (err) {
    ElMessage.error('更新失败')
    console.error(err)
  } finally {
    isLoading.value = false
  }
}

const toggleUserStatus = async (user: User) => {
  const action = user.is_active ? '停用' : '激活'

  ElMessageBox.confirm(`确定要${action}此用户吗?`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(async () => {
      try {
        if (user.is_active) {
          await authStore.deactivateUser(user.id)
        } else {
          await authStore.activateUser(user.id)
        }

        ElMessage.success(`用户已${action}`)
        await loadUsers()
      } catch (err) {
        ElMessage.error(`${action}失败`)
        console.error(err)
      }
    })
    .catch(() => {})
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.user-management {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title {
  font-size: 18px;
  font-weight: bold;
}
</style>