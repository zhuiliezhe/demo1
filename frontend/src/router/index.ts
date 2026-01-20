import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import MainLayout from '../layout/MainLayout.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/login',
            name: 'login',
            component: Login
        },
        {
            path: '/',
            component: MainLayout,
            redirect: '/dashboard',
            children: [
                {
                    path: 'dashboard',
                    name: 'dashboard',
                    component: () => import('../views/Dashboard.vue'),
                    meta: { title: '工作台' }
                },
                {
                    path: 'customers',
                    name: 'customers',
                    component: () => import('../views/CustomerList.vue'),
                    meta: { title: '客户管理', module: 'customer' }
                },
                {
                    path: 'bills',
                    name: 'bills',
                    component: () => import('../views/BillList.vue'),
                    meta: { title: '账单管理', module: 'bill' }
                },
                {
                    path: 'settings/projects',
                    name: 'project-settings',
                    component: () => import('../views/settings/ProjectList.vue'),
                    meta: { title: '项目配置', module: 'settings' }
                },
                {
                    path: 'settings/buildings',
                    name: 'building-settings',
                    component: () => import('../views/settings/BuildingList.vue'),
                    meta: { title: '楼宇管理', module: 'settings' }
                },
                {
                    path: 'settings/templates',
                    name: 'Templates',
                    component: () => import('../views/settings/TemplateList.vue'),
                    meta: { title: '模版管理', module: 'settings' }
                },
                {
                    path: 'analysis',
                    name: 'analysis',
                    component: () => import('../views/FinanceAnalysis.vue'),
                    meta: { title: '财务分析', module: 'analysis' }
                },
                {
                    path: 'settings/users',
                    name: 'Users',
                    component: () => import('../views/settings/UserList.vue'),
                    meta: { title: '用户管理', module: 'settings' }
                }
            ]
        }
    ]
})

import { useAuthStore } from '../stores/auth'

router.beforeEach(async (to, _from, next) => {
    const token = localStorage.getItem('token')

    if (to.name !== 'login' && !token) {
        next({ name: 'login' })
        return
    }

    if (token) {
        const authStore = useAuthStore()
        if (!authStore.user) {
            try {
                await authStore.fetchUser()
            } catch (e) {
                // If fetch fails (invalid token), logout
                authStore.logout()
                next({ name: 'login' })
                return
            }
        }

        // Permission Check
        if (to.meta.module) {
            const user = authStore.user
            if (user) {
                const isSuper = user.role === 'admin' || user.is_superuser
                const modules = user.modules || []

                if (!isSuper && !modules.includes(to.meta.module as string)) {
                    // Redirect to dashboard or show unauthorized
                    next({ name: 'dashboard' }) // Fallback
                    return
                }
            }
        }
    }

    next()
})

export default router
