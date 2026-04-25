import { httpClient } from './http'

// ============ 权限数据类型 ============

export interface PermissionAssignData {
  permission: 'admin' | 'author' | 'reader'
}

export interface MemberInfo {
  user_id: number
  username: string
  email: string
  full_name?: string
  permission: 'admin' | 'author' | 'reader'
  is_active: boolean
  assigned_at: string
}

// ============ 组织权限接口 ============

/**
 * 为组织成员分配权限
 */
export const assignOrgPermission = (
  orgId: number,
  userId: number,
  data: PermissionAssignData
): Promise<any> => {
  return httpClient
    .post(`/permissions/organizations/${orgId}/users/${userId}`, data)
    .then((res) => res.data)
}

/**
 * 获取组织成员列表
 */
export interface OrgMembersResponse {
  organization_id: number
  total: number
  skip: number
  limit: number
  members: MemberInfo[]
}

export const getOrgMembers = (
  orgId: number,
  skip: number = 0,
  limit: number = 100
): Promise<OrgMembersResponse> => {
  return httpClient
    .get(`/permissions/organizations/${orgId}/members`, { params: { skip, limit } })
    .then((res) => res.data)
}

/**
 * 修改组织成员权限
 */
export const updateOrgPermission = (
  orgId: number,
  userId: number,
  data: PermissionAssignData
): Promise<any> => {
  return httpClient
    .patch(`/permissions/organizations/${orgId}/users/${userId}`, data)
    .then((res) => res.data)
}

/**
 * 移除组织成员
 */
export const removeOrgMember = (orgId: number, userId: number): Promise<any> => {
  return httpClient
    .delete(`/permissions/organizations/${orgId}/users/${userId}`)
    .then((res) => res.data)
}

/**
 * 获取用户所属组织
 */
export interface UserOrgResponse {
  user_id: number
  total: number
  organizations: Array<{
    organization_id: number
    organization_name: string
    permission: string
    assigned_at: string
  }>
}

export const getUserOrganizations = (
  userId: number,
  skip: number = 0,
  limit: number = 100
): Promise<UserOrgResponse> => {
  return httpClient
    .get(`/permissions/users/${userId}/organizations`, { params: { skip, limit } })
    .then((res) => res.data)
}

// ============ 项目权限接口 ============

/**
 * 为项目成员分配权限
 */
export const assignProjectPermission = (
  projectId: number,
  userId: number,
  data: PermissionAssignData
): Promise<any> => {
  return httpClient
    .post(`/permissions/projects/${projectId}/users/${userId}`, data)
    .then((res) => res.data)
}

/**
 * 获取项目成员列表
 */
export interface ProjectMembersResponse {
  project_id: number
  total: number
  skip: number
  limit: number
  members: MemberInfo[]
}

export const getProjectMembers = (
  projectId: number,
  skip: number = 0,
  limit: number = 100
): Promise<ProjectMembersResponse> => {
  return httpClient
    .get(`/permissions/projects/${projectId}/members`, { params: { skip, limit } })
    .then((res) => res.data)
}

/**
 * 修改项目成员权限
 */
export const updateProjectPermission = (
  projectId: number,
  userId: number,
  data: PermissionAssignData
): Promise<any> => {
  return httpClient
    .patch(`/permissions/projects/${projectId}/users/${userId}`, data)
    .then((res) => res.data)
}

/**
 * 移除项目成员
 */
export const removeProjectMember = (projectId: number, userId: number): Promise<any> => {
  return httpClient
    .delete(`/permissions/projects/${projectId}/users/${userId}`)
    .then((res) => res.data)
}

/**
 * 获取用户所属项目
 */
export interface UserProjectResponse {
  user_id: number
  total: number
  projects: Array<{
    project_id: number
    project_name: string
    permission: string
    assigned_at: string
  }>
}

export const getUserProjects = (
  userId: number,
  skip: number = 0,
  limit: number = 100
): Promise<UserProjectResponse> => {
  return httpClient
    .get(`/permissions/users/${userId}/projects`, { params: { skip, limit } })
    .then((res) => res.data)
}