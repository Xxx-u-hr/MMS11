<template>
  <div class="organizations-view">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">组织管理</span>
          <el-button type="primary">创建组织</el-button>
        </div>
      </template>

      <el-empty description="组织管理功能开发中..." />
    </el-card>
  </div>
</template>

<script setup lang="ts">
// 预留占位 - 后续补全
</script>

<style scoped>
.organizations-view {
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