import { defineStore } from 'pinia'
import request from '../utils/request'

export const useAuthStore = defineStore('auth', {
    state: () => ({
        token: localStorage.getItem('token') || '',
        user: null as any
    }),
    actions: {
        setToken(accessToken: string, refreshToken: string) {
            this.token = accessToken
            localStorage.setItem('token', accessToken)
            localStorage.setItem('refresh', refreshToken)
        },
        async login(form: any) {
            console.log('--- LOGIN ATTEMPT START ---', form)
            try {
                const res: any = await request.post('/auth/login/', form)
                console.log('Login Response:', res)
                this.setToken(res.access, res.refresh)

                if (this.token) {
                    // Fetch full profile
                    await this.fetchUser()
                    console.log('User fetched after login:', this.user)
                }

                return res
            } catch (error) {
                console.error('Login Error details:', error)
                throw error
            }
        },
        async fetchUser() {
            try {
                // Assuming /users/current/ or similar exists. Standard DRF might verify token automatically.
                // Or /auth/user/ if using djoser.
                // Let's use internal API endpoint or assume we can get from /users/?
                // Actually accounts/urls.py might not have /me/. 
                // Let's check MainLayout logic. It assumed '管理员'.
                // We should add a 'me' endpoint or just filter by ID if we decypher token.
                // Easiest is to add 'me' action in UserViewSet or just use a generic endpoint.
                // Let's rely on `request.get('/users/me/')` and if it fails, we handle it.
                // But wait, I didn't verify backend has /me/.
                // Let's assume standard /users/ is accessible and I can filter by my ID or just rely on a new /users/me/.
                // Safest: Add 'me' endpoint to backend UserViewSet now?
                // OR: Decoding the JWT token usually gives user_id. 
                // Let's stick to adding fetchUser and trying /users/me/ which I'll add to backend if missing.

                const res: any = await request.get('/users/me/')
                this.user = res
            } catch (error) {
                console.error('Fetch user failed', error)
            }
        },
        logout() {
            this.token = ''
            this.user = null
            localStorage.removeItem('token')
        }
    }
})
