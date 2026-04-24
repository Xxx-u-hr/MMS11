<template>
  <div class="organizations">
    <el-container>
      <el-header class="header">
        <h2>组织管理</h2>
      </el-header>
      <el-main>
        <el-button type="primary" @click="showCreateDialog = true" style="margin-bottom: 20px">
          创建新组织
        </el-button>

        <el-table :data="organizations" stripe>
          <el-table-column prop="name" label="组织名称" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="created_at" label="创建时间" />
          <el-table-column label="操作" width="200">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="selectOrg(row)">查看</el-button>
              <el-button type="danger" size="small" @click="deleteOrg(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-dialog v-model="showCreateDialog" title="创建新组织">
          <el-form :model="newOrg">
            <el-form-item label="组织名称">
              <el-input v-model="newOrg.name" placeholder="输入组织名称" />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="newOrg.description" type="textarea" placeholder="输入描述" />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showCreateDialog = false">取消</el-button>
            <el-button type="primary" @click="createOrg">创建</el-button>
          </template>
        </el-dialog>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api/axios'
import { ElMessage } from 'element-plus'

const organizations = ref([])
const showCreateDialog = ref(false)
const newOrg = ref({ name: '', description: '' })

const fetchOrganizations = async () => {
  try {
    const response = await api.get('/organizations/')
    organizations.value = response.data
  } catch (error) {
    ElMessage.error('加载组织失败')
  }
}

const createOrg = async () => {
  try {
    await api.post('/organizations/', newOrg.value)
    ElMessage.success('组织创建成功')
    showCreateDialog.value = false
    newOrg.value = { name: '', description: '' }
    fetchOrganizations()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

const deleteOrg = async (id: number) => {
  ElMessage.info('删除功能将在后续版本实现')
}

const selectOrg = (row: any) => {
  ElMessage.info(`已选择组织: ${row.name}`)
}

onMounted(() => {
  fetchOrganizations()
})
</script>

<style scoped>
.organizations {
  padding: 20px;
}

.header {
  background-color: #f5f7fa;
  padding: 20px;
  border-bottom: 1px solid #ddd;
}
</style>