<template>
  <div class="login-container">
    <div class="login-box">
      <div class="logo">
        <h1>MMS</h1>
        <p>Model Management System</p>
      </div>

      <el-tabs v-model="activeTab">
        <!-- 登录标签 -->
        <el-tab-pane label="登录" name="login">
          <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules">
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                style="width: 100%"
                :loading="isLoginLoading"
                @click="handleLogin"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <p v-if="loginError" class="error-message">{{ loginError }}</p>
        </el-tab-pane>

        <!-- 注册标签 -->
        <el-tab-pane label="注册" name="register">
          <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="registerForm.username" placeholder="请输入用户名" />
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input v-model="registerForm.email" type="email" placeholder="请输入邮箱" />
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="请输入密码"
                show-password
              />
            </el-form-item>

            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="请再次输入密码"
                show-password
              />
            </el-form-item>

            <el-form-item label="全名" prop="full_name">
              <el-input v-model="registerForm.full_name" placeholder="请输入全名（可选）" />
            </el-form-item>

            <el-form-item label="角色" prop="role">
              <el-select v-model="registerForm.role" placeholder="选择用户角色">
                <el-option label="管理员 (Admin)" value="admin" />
                <el-option label="编辑者 (Author)" value="author" />
                <el-option label="读者 (Reader)" value="reader" />
              </el-select>
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                style="width: 100%"
                :loading="isRegisterLoading"
                @click="handleRegister"
              >
                注册
              </el-button>
            </el-form-item>
          </el-form>

          <p v-if="registerError" class="error-message">{{ registerError }}</p>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, type FormInstance } from 'element-plus'
import { toApiErrorMessage } from '@/api/http'

const router = useRouter()
const authStore = useAuthStore()

const activeTab = ref('login')
const loginFormRef = ref<FormInstance>()
const registerFormRef = ref<FormInstance>()
const isLoginLoading = ref(false)
const isRegisterLoading = ref(false)
const loginError = ref('')
const registerError = ref('')

// 登录表单
const loginForm = reactive({
  username: '',
  password: '',
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

// 注册表单
const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  full_name: '',
  role: 'reader',
})

const validatePasswd = (rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱', trigger: 'blur' },
  ],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  confirmPassword: [{ validator: validatePasswd, trigger: 'blur' }],
  full_name: [{ required: false }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

// 处理登录
const handleLogin = async () => {
  if (!loginFormRef.value) return

  await loginFormRef.value.validate(async (valid) => {
    if (!valid) return

    isLoginLoading.value = true
    loginError.value = ''

    try {
      // 调用登录接口
      const result = await authStore.login({
        username: loginForm.username,
        password: loginForm.password,
      })

      console.log('Login result:', result)
      console.log('Current user:', authStore.currentUser)
      console.log('Is authenticated:', authStore.isAuthenticated)

      // 显示成功消息
      ElMessage.success({
        message: '登录成功',
        duration: 1500,
        onClose: async () => {
          // 在消息关闭后导航
          await router.push('/dashboard/home').catch((err) => {
            console.error('Navigation error:', err)
          })
        },
      })

      // 清空表单
      loginForm.username = ''
      loginForm.password = ''
    } catch (err: any) {
      console.error('Login error:', err)
      const errorMsg = toApiErrorMessage(err, '登录失败')
      loginError.value = errorMsg
      ElMessage.error(errorMsg)
    } finally {
      isLoginLoading.value = false
    }
  })
}

// 处理注册
const handleRegister = async () => {
  if (!registerFormRef.value) return

  await registerFormRef.value.validate(async (valid) => {
    if (!valid) return

    isRegisterLoading.value = true
    registerError.value = ''

    try {
      const user = await authStore.register({
        username: registerForm.username,
        email: registerForm.email,
        password: registerForm.password,
        full_name: registerForm.full_name,
        role: registerForm.role as 'admin' | 'author' | 'reader',
      })

      ElMessage.success('注册成功，请登录')

      // 切换到登录标签，并填充用户名
      activeTab.value = 'login'
      loginForm.username = registerForm.username
      loginForm.password = ''

      // 清空注册表单
      registerFormRef.value.resetFields()
      registerForm.role = 'reader'
    } catch (err: any) {
      console.error('Register error:', err)
      const errorMsg = toApiErrorMessage(err, '注册失败')
      registerError.value = errorMsg
      ElMessage.error(errorMsg)
    } finally {
      isRegisterLoading.value = false
    }
  })
}

// 监听authStore中的错误
watch(
  () => authStore.error,
  (newError) => {
    if (newError) {
      loginError.value = newError
    }
  }
)
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-box {
  background: white;
  border-radius: 8px;
  padding: 40px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.logo {
  text-align: center;
  margin-bottom: 30px;
}

.logo h1 {
  font-size: 32px;
  margin: 0;
  color: #667eea;
}

.logo p {
  margin: 8px 0 0 0;
  color: #999;
  font-size: 14px;
}

.error-message {
  color: #f56c6c;
  font-size: 12px;
  margin-top: 10px;
  text-align: center;
}

:deep(.el-tabs__nav-wrap::after) {
  background-color: transparent;
}
</style>