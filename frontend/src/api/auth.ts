import { httpClient } from './http'

// ============ 认证接口 ============

export interface RegisterData {
  username: string
  email: string
  password: string
  full_name?: string
  role?: 'admin' | 'author' | 'reader'
}

export interface LoginData {
  username: string
  password: string
}

export interface UserResponse {
  id: number
  username: string
  email: string
  full_name?: string
  role: 'admin' | 'author' | 'reader'
  is_active: boolean
  created_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

/**
 * 用户注册
 */
export const register = (data: RegisterData): Promise<UserResponse> => {
  return httpClient.post('/auth/register', data).then((res) => res.data)
}

/**
 * 用户登录
 */
export const login = (data: LoginData): Promise<TokenResponse> => {
  return httpClient.post('/auth/login', data).then((res) => res.data)
}

/**
 * 获取当前用户信息
 */
export const getCurrentUser = (): Promise<UserResponse> => {
  return httpClient.get('/auth/me').then((res) => res.data)
}

// ============ Admin 用户管理接口 ============

/**
 * 获取所有用户列表
 */
export const getAllUsers = (skip: number = 0, limit: number = 100): Promise<UserResponse[]> => {
  return httpClient.get('/auth/admin/users', { params: { skip, limit } }).then((res) => res.data)
}

/**
 * 按角色筛选用户
 */
export const getUsersByRole = (
  role: 'admin' | 'author' | 'reader',
  skip: number = 0,
  limit: number = 100
): Promise<UserResponse[]> => {
  return httpClient
    .get(`/auth/admin/users/role/${role}`, { params: { skip, limit } })
    .then((res) => res.data)
}

/**
 * 获取用户统计信息
 */
export const getUsersCount = (): Promise<{ total_users: number; active_users: number; inactive_users: number }> => {
  return httpClient.get('/auth/admin/users/count').then((res) => res.data)
}

/**
 * 获取指定用户详情
 */
export const getUserDetail = (userId: number): Promise<UserResponse> => {
  return httpClient.get(`/auth/admin/users/${userId}`).then((res) => res.data)
}

export interface UserUpdateData {
  role?: 'admin' | 'author' | 'reader'
  is_active?: boolean
  full_name?: string
}

/**
 * 更新用户信息
 */
export const updateUser = (userId: number, data: UserUpdateData): Promise<UserResponse> => {
  return httpClient.patch(`/auth/admin/users/${userId}`, data).then((res) => res.data)
}

/**
 * 停用用户
 */
export const deactivateUser = (userId: number): Promise<{ message: string; user_id: number }> => {
  return httpClient.post(`/auth/admin/users/${userId}/deactivate`).then((res) => res.data)
}

/**
 * 激活用户
 */
export const activateUser = (userId: number): Promise<{ message: string; user_id: number }> => {
  return httpClient.post(`/auth/admin/users/${userId}/activate`).then((res) => res.data)
}

/**
 * 修改用户角色
 */
export const changeUserRole = (
  userId: number,
  role: 'admin' | 'author' | 'reader'
): Promise<{ message: string; user_id: number; new_role: string }> => {
  return httpClient.post(`/auth/admin/users/${userId}/change-role`, { role }).then((res) => res.data)
}