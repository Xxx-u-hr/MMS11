<template>
  <div id="app">
    <router-view></router-view>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

onMounted(async () => {
  console.log('App mounted, loading auth from storage...')

  // 从本地存储加载用户信息
  authStore.loadFromStorage()

  // 如果用户已登录，验证token是否有效
  if (authStore.isAuthenticated) {
    console.log('User authenticated, verifying...')
    try {
      await authStore.fetchCurrentUser()
      console.log('User verified successfully')
    } catch (err) {
      console.error('User verification failed:', err)
      authStore.logout()
      router.push('/login')
    }
  } else {
    console.log('User not authenticated')
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    'Noto Sans', sans-serif, 'Apple Color Emoji', 'Segoe UI Emoji', 'Segoe UI Symbol',
    'Noto Color Emoji';
}

#app {
  width: 100%;
  height: 100vh;
}
</style>