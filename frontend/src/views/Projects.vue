<template>
  <div class="projects">
    <el-container>
      <el-header class="header">
        <h2>项目管理</h2>
      </el-header>
      <el-main>
        <el-button type="primary" @click="showCreateDialog = true" style="margin-bottom: 20px">
          创建新项目
        </el-button>

        <el-table :data="projects" stripe>
          <el-table-column prop="name" label="项目名称" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="organization_id" label="所属组织ID" />
          <el-table-column prop="created_at" label="创建时间" />
          <el-table-column label="操作" width="200">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="selectProject(row)">查看</el-button>
              <el-button type="danger" size="small" @click="deleteProject(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-dialog v-model="showCreateDialog" title="创建新项目">
          <el-form :model="newProject">
            <el-form-item label="项目名称">
              <el-input v-model="newProject.name" placeholder="输入项目名称" />
            </el-form-item>
            <el-form-item label="所属组织ID">
              <el-input v-model.number="newProject.organization_id" type="number" placeholder="输入组织ID" />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="newProject.description" type="textarea" placeholder="输入描述" />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showCreateDialog = false">取消</el-button>
            <el-button type="primary" @click="createProject">创建</el-button>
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

const projects = ref([])
const showCreateDialog = ref(false)
const newProject = ref({ name: '', organization_id: null, description: '' })

const fetchProjects = async () => {
  try {
    const response = await api.get('/projects/', { params: { org_id: 1 } })
    projects.value = response.data
  } catch (error) {
    ElMessage.info('暂无项目数据')
  }
}

const createProject = async () => {
  try {
    await api.post('/projects/', newProject.value)
    ElMessage.success('项目创建成功')
    showCreateDialog.value = false
    newProject.value = { name: '', organization_id: null, description: '' }
    fetchProjects()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

const deleteProject = async (id: number) => {
  ElMessage.info('删除功能将在后续版本实现')
}

const selectProject = (row: any) => {
  ElMessage.info(`已选择项目: ${row.name}`)
}

onMounted(() => {
  fetchProjects()
})
</script>

<style scoped>
.projects {
  padding: 20px;
}

.header {
  background-color: #f5f7fa;
  padding: 20px;
  border-bottom: 1px solid #ddd;
}
</style>