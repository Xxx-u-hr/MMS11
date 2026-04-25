<template>
  <div class="permission-management">
    <el-row :gutter="20">
      <!-- 组织权限管理 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span class="title">组织权限管理</span>
          </template>

          <el-form :model="orgForm" label-width="100px" style="margin-bottom: 20px">
            <el-form-item label="组织ID">
              <el-input-number v-model="orgForm.orgId" :min="1" />
            </el-form-item>

            <el-form-item label="用户ID">
              <el-input-number v-model="orgForm.userId" :min="1" />
            </el-form-item>

            <el-form-item label="权限">
              <el-select v-model="orgForm.permission">
                <el-option label="管理员" value="admin" />
                <el-option label="编辑者" value="author" />
                <el-option label="读者" value="reader" />
              </el-select>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="assignOrgPermission" :loading="permStore.isLoading">
                分配权限
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <div style="margin-bottom: 20px">
            <el-input-number v-model="orgQueryId" :min="1" placeholder="输入组织ID查询" />
            <el-button @click="queryOrgMembers" style="margin-left: 10px" :loading="permStore.isLoading">
              查询
            </el-button>
          </div>

          <el-table :data="orgMembers" stripe v-loading="permStore.isLoading">
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="permission" label="权限">
              <template #default="{ row }">
                <el-tag :type="getPermTagType(row.permission)">{{ getPermLabel(row.permission) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-popconfirm title="确定移除此成员?" @confirm="removeOrgMember(row.user_id, row.organization_id)">
                  <template #reference>
                    <el-button link type="danger">移除</el-button>
                  </template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 项目权限管理 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span class="title">项目权限管理</span>
          </template>

          <el-form :model="projForm" label-width="100px" style="margin-bottom: 20px">
            <el-form-item label="项目ID">
              <el-input-number v-model="projForm.projectId" :min="1" />
            </el-form-item>

            <el-form-item label="用户ID">
              <el-input-number v-model="projForm.userId" :min="1" />
            </el-form-item>

            <el-form-item label="权限">
              <el-select v-model="projForm.permission">
                <el-option label="管理员" value="admin" />
                <el-option label="编辑者" value="author" />
                <el-option label="读者" value="reader" />
              </el-select>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="assignProjectPermission" :loading="permStore.isLoading">
                分配权限
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <div style="margin-bottom: 20px">
            <el-input-number v-model="projQueryId" :min="1" placeholder="输入项目ID查询" />
            <el-button @click="queryProjectMembers" style="margin-left: 10px" :loading="permStore.isLoading">
              查询
            </el-button>
          </div>

          <el-table :data="projMembers" stripe v-loading="permStore.isLoading">
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="permission" label="权限">
              <template #default="{ row }">
                <el-tag :type="getPermTagType(row.permission)">{{ getPermLabel(row.permission) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-popconfirm title="确定移除此成员?" @confirm="removeProjectMember(row.user_id, row.project_id)">
                  <template #reference>
                    <el-button link type="danger">移除</el-button>
                  </template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { usePermissionStore } from '@/stores/permission'
import { ElMessage } from 'element-plus'

const permStore = usePermissionStore()

// 组织权限相关
const orgForm = ref({
  orgId: 1,
  userId: 1,
  permission: 'reader' as 'admin' | 'author' | 'reader',
})
const orgQueryId = ref(1)
const orgMembers = ref([])

// 项目权限相关
const projForm = ref({
  projectId: 1,
  userId: 1,
  permission: 'reader' as 'admin' | 'author' | 'reader',
})
const projQueryId = ref(1)
const projMembers = ref([])

const getPermLabel = (perm: string) => {
  const labels: Record<string, string> = {
    admin: '管理员',
    author: '编辑者',
    reader: '读者',
  }
  return labels[perm] || '未知'
}

const getPermTagType = (perm: string) => {
  const types: Record<string, string> = {
    admin: 'danger',
    author: 'warning',
    reader: 'success',
  }
  return types[perm] || 'info'
}

const assignOrgPermission = async () => {
  try {
    await permStore.assignOrgPermission(
      orgForm.value.orgId,
      orgForm.value.userId,
      orgForm.value.permission
    )
    ElMessage.success('权限分配成功')
    await queryOrgMembers()
  } catch (err) {
    ElMessage.error('权限分配失败')
    console.error(err)
  }
}

const queryOrgMembers = async () => {
  try {
    const result = await permStore.getOrgMembers(orgQueryId.value)
    orgMembers.value = result.members
  } catch (err) {
    ElMessage.error('查询组织成员失败')
    console.error(err)
  }
}

const removeOrgMember = async (userId: number, orgId: number) => {
  try {
    await permStore.removeOrgMember(orgId, userId)
    ElMessage.success('成员已移除')
    await queryOrgMembers()
  } catch (err) {
    ElMessage.error('移除成员失败')
    console.error(err)
  }
}

const assignProjectPermission = async () => {
  try {
    await permStore.assignProjectPermission(
      projForm.value.projectId,
      projForm.value.userId,
      projForm.value.permission
    )
    ElMessage.success('权限分配成功')
    await queryProjectMembers()
  } catch (err) {
    ElMessage.error('权限分配失败')
    console.error(err)
  }
}

const queryProjectMembers = async () => {
  try {
    const result = await permStore.getProjectMembers(projQueryId.value)
    projMembers.value = result.members
  } catch (err) {
    ElMessage.error('查询项目成员失败')
    console.error(err)
  }
}

const removeProjectMember = async (userId: number, projectId: number) => {
  try {
    await permStore.removeProjectMember(projectId, userId)
    ElMessage.success('成员已移除')
    await queryProjectMembers()
  } catch (err) {
    ElMessage.error('移除成员失败')
    console.error(err)
  }
}

onMounted(() => {
  // 初始化
})
</script>

<style scoped>
.permission-management {
  width: 100%;
}

.title {
  font-size: 18px;
  font-weight: bold;
}
</style>