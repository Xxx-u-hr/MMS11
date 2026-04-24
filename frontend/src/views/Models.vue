<template>
  <div class="models">
    <el-container>
      <el-header class="header">
        <h2>模型管理</h2>
      </el-header>
      <el-main>
        <el-button type="primary" @click="showCreateDialog = true" style="margin-bottom: 20px">
          创建新模型
        </el-button>

        <el-table :data="models" stripe>
          <el-table-column prop="name" label="模型名称" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="current_version" label="当前版本" />
          <el-table-column prop="current_branch" label="当前分支" />
          <el-table-column prop="created_at" label="创建时间" />
          <el-table-column label="操作" width="250">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="selectModel(row)">查看</el-button>
              <el-button type="warning" size="small" @click="showVersions(row)">版本历史</el-button>
              <el-button type="danger" size="small" @click="deleteModel(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-dialog v-model="showCreateDialog" title="创建新模型">
          <el-form :model="newModel">
            <el-form-item label="模型名称">
              <el-input v-model="newModel.name" placeholder="输入模型名称" />
            </el-form-item>
            <el-form-item label="所属项目ID">
              <el-input v-model.number="newModel.project_id" type="number" placeholder="输入项目ID" />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="newModel.description" type="textarea" placeholder="输入描述" />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="showCreateDialog = false">取消</el-button>
            <el-button type="primary" @click="createModel">创建</el-button>
          </template>
        </el-dialog>

        <el-dialog v-model="showVersionDialog" title="版本历史">
          <el-table :data="versions" stripe>
            <el-table-column prop="version_number" label="版本号" />
            <el-table-column prop="tag" label="标签" />
            <el-table-column prop="branch" label="分支" />
            <el-table-column prop="commit_message" label="提交信息" />
            <el-table-column prop="created_at" label="创建时间" />
          </el-table>
        </el-dialog>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api/axios'
import { ElMessage } from 'element-plus'

const models = ref([])
const versions = ref([])
const showCreateDialog = ref(false)
const showVersionDialog = ref(false)
const newModel = ref({ name: '', project_id: null, description: '' })
const selectedModelId = ref(null)

const fetchModels = async () => {
  try {
    const response = await api.get('/models/project/1')
    models.value = response.data
  } catch (error) {
    ElMessage.info('暂无模型数据')
  }
}

const createModel = async () => {
  try {
    await api.post('/models/', newModel.value)
    ElMessage.success('模型创建成功')
    showCreateDialog.value = false
    newModel.value = { name: '', project_id: null, description: '' }
    fetchModels()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

const deleteModel = async (id: number) => {
  ElMessage.info('删除功能将在后续版本实现')
}

const selectModel = (row: any) => {
  ElMessage.info(`已选择模型: ${row.name}`)
}

const showVersions = async (row: any) => {
  try {
    selectedModelId.value = row.id
    const response = await api.get(`/models/${row.id}/versions`)
    versions.value = response.data
    showVersionDialog.value = true
  } catch (error) {
    ElMessage.error('加载版本历史失败')
  }
}

onMounted(() => {
  fetchModels()
})
</script>

<style scoped>
.models {
  padding: 20px;
}

.header {
  background-color: #f5f7fa;
  padding: 20px;
  border-bottom: 1px solid #ddd;
}
</style>