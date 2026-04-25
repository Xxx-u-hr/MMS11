import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'
import { toApiErrorMessage } from '@/api/http'

export interface User {
  id: number
  username: string
  email: string
  full_name?: string
  role: 'admin' | 'author' | 'reader'
  is_active: boolean
  created_at: string
}

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const currentUser = ref<User | null>(null)
  const accessToken = ref<string>('')
  const isLoading = ref(false)
  const error = ref<string>('')

  // 计算属性
  const isAuthenticated = computed(() => {
    const hasToken = !!accessToken.value
    const hasUser = !!currentUser.value
    console.log('isAuthenticated computed:', { hasToken, hasUser, result: hasToken && hasUser })
    return hasToken && hasUser
  })

  const isAdmin = computed(() => currentUser.value?.role === 'admin')
  const isAuthor = computed(() => currentUser.value?.role === 'author')
  const isReader = computed(() => currentUser.value?.role === 'reader')
  const isActive = computed(() => currentUser.value?.is_active)

  // 方法
  const register = async (data: authApi.RegisterData) => {
    isLoading.value = true
    error.value = ''
    try {
      const user = await authApi.register(data)
      console.log('Register success:', user)
      return user
    } catch (err: any) {
      const errorMsg = toApiErrorMessage(err, '注册失败')
      error.value = errorMsg
      console.error('Register error:', err)
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const login = async (data: authApi.LoginData) => {
    isLoading.value = true
    error.value = ''
    try {
      console.log('Starting login process...')

      // 获取token
      const tokenData = await authApi.login(data)
      console.log('Token received:', tokenData)

      accessToken.value = tokenData.access_token
      localStorage.setItem('access_token', tokenData.access_token)
      console.log('Token saved to localStorage')

      // 获取用户信息
      const user = await authApi.getCurrentUser()
      console.log('User info received:', user)

      currentUser.value = user
      localStorage.setItem('current_user', JSON.stringify(user))
      console.log('User info saved to localStorage')

      console.log('Login successful, isAuthenticated:', isAuthenticated.value)
      return user
    } catch (err: any) {
      const errorMsg = toApiErrorMessage(err, '登录失败')
      error.value = errorMsg
      console.error('Login error:', err)
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const logout = () => {
    console.log('Logging out...')
    currentUser.value = null
    accessToken.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('current_user')
  }

  const fetchCurrentUser = async () => {
    try {
      const user = await authApi.getCurrentUser()
      currentUser.value = user
      localStorage.setItem('current_user', JSON.stringify(user))
      return user
    } catch (err: any) {
      error.value = toApiErrorMessage(err, '获取用户信息失败')
      console.error('Fetch user error:', err)
      throw err
    }
  }

  const loadFromStorage = () => {
    console.log('Loading from storage...')
    const token = localStorage.getItem('access_token')
    const user = localStorage.getItem('current_user')

    if (token) {
      accessToken.value = token
      console.log('Token loaded from storage')
    }

    if (user) {
      try {
        currentUser.value = JSON.parse(user)
        console.log('User loaded from storage:', currentUser.value)
      } catch (err) {
        console.error('Failed to parse user data', err)
      }
    }

    console.log('After loading - isAuthenticated:', isAuthenticated.value)
  }

  // Admin方法
  const getAllUsers = async (skip: number = 0, limit: number = 100) => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.getAllUsers(skip, limit)
  }

  const getUsersByRole = async (
    role: 'admin' | 'author' | 'reader',
    skip: number = 0,
    limit: number = 100
  ) => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.getUsersByRole(role, skip, limit)
  }

  const getUsersCount = async () => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.getUsersCount()
  }

  const getUserDetail = async (userId: number) => {
    return authApi.getUserDetail(userId)
  }

  const updateUser = async (userId: number, data: authApi.UserUpdateData) => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.updateUser(userId, data)
  }

  const deactivateUser = async (userId: number) => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.deactivateUser(userId)
  }

  const activateUser = async (userId: number) => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.activateUser(userId)
  }

  const changeUserRole = async (userId: number, role: 'admin' | 'author' | 'reader') => {
    if (!isAdmin.value) {
      throw new Error('只有管理员可以执行此操作')
    }
    return authApi.changeUserRole(userId, role)
  }

  return {
    // 状态
    currentUser,
    accessToken,
    isLoading,
    error,
    // 计算属性
    isAuthenticated,
    isAdmin,
    isAuthor,
    isReader,
    isActive,
    // 方法
    register,
    login,
    logout,
    fetchCurrentUser,
    loadFromStorage,
    getAllUsers,
    getUsersByRole,
    getUsersCount,
    getUserDetail,
    updateUser,
    deactivateUser,
    activateUser,
    changeUserRole,
  }
})