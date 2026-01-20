<template>
  <div class="login-container">
    <div class="login-content">
        <div class="brand-section">
            <h1 class="brand-title">园区数字化管理平台</h1>
            <p class="brand-desc">高效 · 智能 · 便捷的租赁财务管家</p>
        </div>
        
        <el-card class="login-card">
          <div class="login-header">
              <h3>欢迎回来</h3>
              <p>请登录您的账号以继续</p>
          </div>
          
          <el-form :model="form" :rules="rules" ref="loginFormRef" label-position="top" size="large" class="login-form">
            <el-form-item prop="username" label="用户名">
              <el-input v-model="form.username" placeholder="请输入用户名" id="username" name="username">
                  <template #prefix>
                      <el-icon><User /></el-icon>
                  </template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="password" label="密码" style="margin-top: 20px">
              <el-input 
                v-model="form.password" 
                type="password" 
                placeholder="请输入密码" 
                show-password 
                @keyup.enter="handleLogin"
                id="password"
                name="password"
              >
                  <template #prefix>
                      <el-icon><Lock /></el-icon>
                  </template>
              </el-input>
            </el-form-item>
            
            <div class="form-actions">
                  <el-checkbox v-model="rememberMe" id="rememberMe" name="rememberMe">记住我</el-checkbox>
                  <el-link type="primary" underline="never">忘记密码？</el-link>
            </div>
            
            <el-button type="primary" class="login-btn" @click="handleLogin" :loading="loading" round>
                立即登录
            </el-button>
          </el-form>
          
          <div class="login-footer">
              <span>还没有账号？ <el-link type="primary">联系管理员</el-link></span>
          </div>
        </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const loginFormRef = ref()
const loading = ref(false)
const rememberMe = ref(true)

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
    if (!loginFormRef.value) return
    await loginFormRef.value.validate(async (valid: boolean) => {
        if (valid) {
            loading.value = true
            try {
                await authStore.login(form)
                ElMessage.success({
                    message: '登录成功，欢迎回来',
                    plain: true,
                })
                router.push('/')
            } catch (error: any) {
                console.error(error)
            } finally {
                loading.value = false
            }
        }
    })
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  width: 100vw;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

/* Abstract shapes background */
.login-container::before {
    content: '';
    position: absolute;
    width: 600px;
    height: 600px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 50%;
    top: -100px;
    left: -100px;
    filter: blur(80px);
}

.login-container::after {
    content: '';
    position: absolute;
    width: 500px;
    height: 500px;
    background: rgba(255, 255, 255, 0.15);
    border-radius: 50%;
    bottom: -50px;
    right: -50px;
    filter: blur(60px);
}

.login-content {
    display: flex;
    gap: 80px;
    align-items: center;
    z-index: 10;
    max-width: 1200px;
    width: 90%;
    justify-content: center;
}

.brand-section {
    color: white;
    text-shadow: 0 4px 10px rgba(0,0,0,0.1);
}

.brand-title {
    font-size: 48px;
    font-weight: 800;
    margin: 0;
    letter-spacing: 1px;
}

.brand-desc {
    font-size: 20px;
    opacity: 0.9;
    margin-top: 16px;
    font-weight: 300;
}

.login-card {
  width: 440px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 40px 30px;
}

.login-header h3 {
    margin: 0 0 8px 0;
    font-size: 26px;
    color: var(--text-main);
    font-weight: 700;
}

.login-header p {
    margin: 0 0 30px 0;
    color: var(--text-secondary);
    font-size: 14px;
}

.login-form :deep(.el-input__wrapper) {
    box-shadow: none !important;
    background-color: #f3f4f6;
    border: 1px solid transparent;
    transition: all 0.3s;
}

.login-form :deep(.el-input__wrapper.is-focus) {
    background-color: #fff;
    border-color: var(--primary-color);
    box-shadow: 0 0 0 1px var(--primary-color) !important;
}

.form-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    margin-top: 10px;
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  letter-spacing: 1px;
  background: linear-gradient(to right, #4f46e5, #6366f1);
  border: none;
}

.login-btn:hover {
    background: linear-gradient(to right, #4338ca, #4f46e5);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
}

.login-footer {
    text-align: center;
    margin-top: 24px;
    font-size: 14px;
    color: #6b7280;
}

@media (max-width: 900px) {
    .login-content {
        flex-direction: column;
        gap: 40px;
    }
    
    .brand-section {
        text-align: center;
    }
    
    .brand-title {
        font-size: 36px;
    }
}
</style>
