import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/axios'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<any>(null)
  const token = ref<string | null>(localStorage.getItem('access_token'))

  const register = async (username: string, email: string, password: string, fullName: string) => {
    const response = await api.post('/auth/register', {
      username,
      email,
      full_name: fullName,
      password,
    })
    return response.data
  }

  const login = async (username: string, password: string) => {
    const response = await api.post('/auth/login', {
      username,
      password,
    })
    token.value = response.data.access_token
    localStorage.setItem('access_token', response.data.access_token)

    // 获取用户信息
    const userResponse = await api.get('/auth/me')
    user.value = userResponse.data
    return response.data
  }

  const logout = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('access_token')
  }

  return { user, token, register, login, logout }
})