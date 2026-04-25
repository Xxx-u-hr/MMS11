import axios, { AxiosError } from 'axios'

// 开发环境默认走Vite代理，避免跨域和地址不一致问题
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const httpClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
})

httpClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

httpClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('current_user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const toApiErrorMessage = (error: unknown, fallback: string): string => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string }>
    if (axiosError.response?.data?.detail) {
      return axiosError.response.data.detail
    }
    if (axiosError.code === 'ECONNABORTED') {
      return '请求超时，请检查后端服务状态'
    }
    if (!axiosError.response) {
      return '无法连接后端服务，请确认后端已启动且地址配置正确'
    }
  }
  return fallback
}

export { API_BASE_URL }
