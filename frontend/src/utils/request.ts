import axios from 'axios'
import { ElMessage } from 'element-plus'

const service = axios.create({
    baseURL: '/api',
    timeout: 10000 // Increased to 10s for document overhead
})

service.interceptors.request.use(
    config => {
        const token = localStorage.getItem('token')
        if (token) {
            // console.log('Attaching token:', token.substring(0, 10) + '...')
            config.headers = config.headers || {}
            config.headers['Authorization'] = `Bearer ${token}`
        } else {
            // Only warn if it's not a login request and not a public asset
            const isPublic = config.url?.includes('/auth/login/')
            if (!isPublic) {
                console.warn('No token found in localStorage for:', config.url)
            }
        }
        return config
    },
    error => {
        return Promise.reject(error)
    }
)

service.interceptors.response.use(
    response => {
        if (response.config.responseType === 'blob' && response.data instanceof Blob) {
            if (response.data.type.includes('application/json')) {
                return new Promise((_, reject) => {
                    const reader = new FileReader()
                    reader.onload = () => {
                        try {
                            const res = JSON.parse(reader.result as string)
                            ElMessage.error(res.error || res.message || '下载失败')
                            reject(new Error(res.error || 'Download failed'))
                        } catch (e) {
                            reject(new Error('Download failed with invalid JSON'))
                        }
                    }
                    reader.onerror = () => reject(new Error('Failed to read blob error'))
                    reader.readAsText(response.data)
                })
            } else if (response.data.type.includes('text/html')) {
                // If we got HTML (e.g. 500 server error page), treat as error
                ElMessage.error('服务器错误 (500)')
                return Promise.reject(new Error('Server returned HTML error instead of file'))
            }
            // Return full response for blobs so confirmGeneration can access res.data
            return response
        }

        const data = response.data

        // Automatic Number Parsing for Financial Fields
        // This solves 'Invalid prop: expected Number got String' for el-input-number
        const parseFinancialFields = (obj: any) => {
            if (!obj || typeof obj !== 'object') return

            // List of fields that are definitely money/numbers in our API
            const numericFields = ['amount', 'amount_total', 'amount_paid', 'price', 'balance', 'monthly_rent', 'monthly_property_fee', 'contract_bond', 'decoration_bond', 'unit_rent_price']

            for (const key in obj) {
                const val = obj[key]
                if (numericFields.includes(key) && typeof val === 'string') {
                    // Parse only if it looks like a number
                    if (!val) {
                        obj[key] = 0
                    } else if (!isNaN(Number(val))) {
                        obj[key] = Number(val)
                    }
                } else if (typeof val === 'object') {
                    // Recurse (be careful of depth, but usually API is shallow)
                    parseFinancialFields(val)
                }
            }
        }

        if (data) {
            if (Array.isArray(data)) {
                data.forEach(item => parseFinancialFields(item))
            } else if (data.results && Array.isArray(data.results)) {
                // Paginated response
                data.results.forEach((item: any) => parseFinancialFields(item))
            } else {
                parseFinancialFields(data)
            }
        }

        return data
    },
    error => {
        // Don't redirect if it's a login attempt failure
        const isLoginRequest = error.config?.url?.includes('/auth/login/')

        if (error.response && error.response.status === 401 && !isLoginRequest) {
            ElMessage.error('登录失效，请重新登录')
            localStorage.removeItem('token')
            localStorage.removeItem('refresh')
            // Use window.location to ensure full reload/redirect
            window.location.href = '/login'
        } else {
            ElMessage.error(error.message || 'Request Error')
        }
        return Promise.reject(error)
    }
)

export default service
