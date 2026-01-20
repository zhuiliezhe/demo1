<template>
  <el-container class="layout-container">
    <el-aside width="240px" class="aside-container">
      <div class="logo">
        <el-icon :size="24" class="logo-icon"><OfficeBuilding /></el-icon>
        <span>园区租赁管理</span>
      </div>
      <el-menu
        active-text-color="#ffffff"
        background-color="#1e293b"
        class="el-menu-vertical"
        default-active="/dashboard"
        text-color="#94a3b8"
        router
        :default-openeds="['2', '3', '4']"
      >
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        
        <el-sub-menu index="2" v-if="hasModule('customer')">
          <template #title>
            <el-icon><UserFilled /></el-icon>
            <span>客户与租赁</span>
          </template>
          <el-menu-item index="/customers">客户档案管理</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="3" v-if="hasModule('bill') || hasModule('analysis')">
          <template #title>
            <el-icon><Wallet /></el-icon>
            <span>财务中心</span>
          </template>
          <el-menu-item index="/bills" v-if="hasModule('bill')">账单管理</el-menu-item>
          <el-menu-item index="/analysis" v-if="hasModule('analysis')">营收分析</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="4" v-if="hasModule('settings')">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统设置</span>
          </template>
          <el-menu-item index="/settings/projects">项目参数配置</el-menu-item>
          <el-menu-item index="/settings/buildings">楼宇管理</el-menu-item>
          <el-menu-item index="/settings/templates">模版文件管理</el-menu-item>
          <el-menu-item index="/settings/users">用户权限管理</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header>
        <div class="header-left">
             <el-breadcrumb separator="/">
                <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
                <el-breadcrumb-item>{{ currentRouteName }}</el-breadcrumb-item>
             </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click">
             <span class="user-profile">
                <el-avatar :size="32" src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png" />
                <span class="username">{{ authStore.user?.username || '用户' }}</span>
                <el-icon><ArrowDown /></el-icon>
             </span>
             <template #dropdown>
               <el-dropdown-menu>
                 <el-dropdown-item >个人中心</el-dropdown-item>
                 <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
               </el-dropdown-menu>
             </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main>
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const currentRouteName = computed(() => {
    // Simple mapping or route meta title could be used here
    const map: Record<string, string> = {
        '/dashboard': '工作台',
        '/customers': '客户档案',
        '/bills': '账单管理',
        '/analysis': '营收分析'
    }
    return map[route.path] || '当前页面'
})

const hasModule = (moduleName: string) => {
    const user = authStore.user
    if (!user) return false
    // Admin or Superuser sees all
    if (user.role === 'admin' || user.is_superuser) return true
    
    // Check modules list
    const modules = user.modules || []
    return modules.includes(moduleName)
}

const handleLogout = () => {
    authStore.logout()
    router.push('/login')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.aside-container {
    background-color: #1e293b;
    box-shadow: 2px 0 6px rgba(0,0,0,0.1);
    z-index: 10;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  gap: 10px;
  background-color: #0f172a;
}

.el-menu-vertical {
  border-right: none;
}

.el-menu-item.is-active {
    background-color: var(--primary-color) !important;
}

.el-header {
  height: 60px;
  background-color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  z-index: 9;
}

.header-right {
    display: flex;
    align-items: center;
}

.user-profile {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    color: var(--text-main);
}
.username {
    font-size: 14px;
    font-weight: 500;
}

.el-main {
    padding: 0;
    overflow-x: hidden;
}

/* Page Transition */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}
</style>
