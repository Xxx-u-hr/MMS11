import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as permissionApi from '@/api/permissions'

export const usePermissionStore = defineStore('permission', () => {
  const isLoading = ref(false)
  const error = ref<string>('')

  // 组织权限方法
  const assignOrgPermission = async (
    orgId: number,
    userId: number,
    permission: 'admin' | 'author' | 'reader'
  ) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.assignOrgPermission(orgId, userId, { permission })
    } catch (err: any) {
      error.value = err.response?.data?.detail || '分配权限失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const getOrgMembers = async (orgId: number, skip: number = 0, limit: number = 100) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.getOrgMembers(orgId, skip, limit)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取组织成员失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const updateOrgPermission = async (
    orgId: number,
    userId: number,
    permission: 'admin' | 'author' | 'reader'
  ) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.updateOrgPermission(orgId, userId, { permission })
    } catch (err: any) {
      error.value = err.response?.data?.detail || '更新权限失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const removeOrgMember = async (orgId: number, userId: number) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.removeOrgMember(orgId, userId)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '移除成员失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const getUserOrganizations = async (userId: number, skip: number = 0, limit: number = 100) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.getUserOrganizations(userId, skip, limit)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取用户组织失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  // 项目权限方法
  const assignProjectPermission = async (
    projectId: number,
    userId: number,
    permission: 'admin' | 'author' | 'reader'
  ) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.assignProjectPermission(projectId, userId, { permission })
    } catch (err: any) {
      error.value = err.response?.data?.detail || '分配权限失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const getProjectMembers = async (projectId: number, skip: number = 0, limit: number = 100) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.getProjectMembers(projectId, skip, limit)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取项目成员失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const updateProjectPermission = async (
    projectId: number,
    userId: number,
    permission: 'admin' | 'author' | 'reader'
  ) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.updateProjectPermission(projectId, userId, { permission })
    } catch (err: any) {
      error.value = err.response?.data?.detail || '更新权限失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const removeProjectMember = async (projectId: number, userId: number) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.removeProjectMember(projectId, userId)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '移除成员失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const getUserProjects = async (userId: number, skip: number = 0, limit: number = 100) => {
    isLoading.value = true
    error.value = ''
    try {
      return await permissionApi.getUserProjects(userId, skip, limit)
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取用户项目失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  return {
    isLoading,
    error,
    // 组织权限
    assignOrgPermission,
    getOrgMembers,
    updateOrgPermission,
    removeOrgMember,
    getUserOrganizations,
    // 项目权限
    assignProjectPermission,
    getProjectMembers,
    updateProjectPermission,
    removeProjectMember,
    getUserProjects,
  }
})