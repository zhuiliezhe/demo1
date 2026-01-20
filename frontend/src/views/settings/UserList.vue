<template>
  <div class="page-container">
    <div class="header-actions">
      <h3>用户权限管理</h3>
      <el-button type="primary" icon="Plus" @click="openDialog">新增用户</el-button>
    </div>

    <el-table :data="tableData" border style="width: 100%" v-loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="role" label="角色" width="120">
          <template #default="scope">
              <el-tag :type="scope.row.role === 'admin' ? 'danger' : 'primary'">
                  {{ scope.row.role === 'admin' ? '管理员' : '操作员' }}
              </el-tag>
          </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="100">
          <template #default="scope">
              <el-tag :type="scope.row.is_active ? 'success' : 'info'">
                  {{ scope.row.is_active ? '启用' : '禁用' }}
              </el-tag>
          </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button link type="primary" size="small" @click="handlePermissions(scope.row)">分配权限</el-button>
            <el-popconfirm title="重置密码为 123456?" @confirm="handleResetPwd(scope.row)">
                <template #reference>
                     <el-button link type="warning" size="small">重置密码</el-button>
                </template>
            </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" label-width="120px" :rules="rules" ref="formRef">
        <el-form-item label="用户名" prop="username">
            <el-input v-model="form.username" :disabled="!!form.id" id="form_username" name="username" />
        </el-form-item>
        <el-form-item label="登录密码" prop="password" v-if="!form.id">
            <el-input v-model="form.password" type="password" show-password id="form_password" name="password" />
        </el-form-item>
        <el-form-item label="电子邮箱">
            <el-input v-model="form.email" id="form_email" name="email" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
            <el-select v-model="form.role">
                <el-option label="管理员" value="admin" />
                <el-option label="操作员" value="staff" />
            </el-select>
        </el-form-item>
        <el-form-item label="状态" v-if="form.id">
            <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定保存</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- Module Access Dialog -->
    <el-dialog v-model="permDialogVisible" title="配置模块权限" width="500px">
        <el-form label-width="100px">
             <el-form-item label="可访问模块">
                <el-checkbox-group v-model="permForm.modules">
                    <el-checkbox label="customer" name="modules">客户档案管理</el-checkbox>
                    <el-checkbox label="bill" name="modules">账单管理</el-checkbox>
                    <el-checkbox label="analysis" name="modules">营收分析</el-checkbox>
                    <el-checkbox label="settings" name="modules">系统设置</el-checkbox>
                </el-checkbox-group>
            </el-form-item>
        </el-form>
        <template #footer>
            <span class="dialog-footer">
                <el-button @click="permDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="submitPermissions">确定保存</el-button>
            </span>
        </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增用户')
const formRef = ref()

const form = reactive({
    id: null,
    username: '',
    password: '',
    email: '',
    role: 'staff',
    is_active: true
})

// Module Logic
const permDialogVisible = ref(false)
const permForm = reactive({
    user_id: null,
    modules: [] as string[]
})

const rules = {
    username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
    password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
    role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const fetchData = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/users/') // Standard DRF user viewset
        tableData.value = Array.isArray(res) ? res : res.results
    } catch (e: any) {
        console.error(e)
    } finally {
        loading.value = false
    }
}

const openDialog = () => {
    dialogTitle.value = '新增用户'
    dialogVisible.value = true
    Object.assign(form, {
        id: null,
        username: '',
        password: '',
        email: '',
        role: 'staff',
        is_active: true
    })
}

const handleEdit = (row: any) => {
    dialogTitle.value = '编辑用户'
    dialogVisible.value = true
    Object.assign(form, row)
    form.password = '' // Clear password field
}

const submitForm = async () => {
    if (!formRef.value) return
    if (!form.id && !form.password) {
        ElMessage.warning('新增用户必须输入密码')
        return
    }

    await formRef.value.validate(async (valid: boolean) => {
        if (valid) {
            try {
                if (form.id) {
                    const data: any = { ...form }
                    if (!data.password) delete data.password
                    await request.put(`/users/${form.id}/`, data)
                    ElMessage.success('更新成功')
                } else {
                    // Create payload without ID
                    const { id, ...payload } = form
                    await request.post('/users/', payload)
                    ElMessage.success('创建成功')
                }
                dialogVisible.value = false
                fetchData()
            } catch (e: any) {
                console.error(e)
                // Show detailed error message if available
                if (e.response && e.response.data) {
                    const errors = Object.values(e.response.data).flat().join('; ')
                    ElMessage.error(errors || '操作失败')
                } else {
                    ElMessage.error('操作失败')
                }
            }
        }
    })
}

const handleResetPwd = async (row: any) => {
    try {
        await request.patch(`/users/${row.id}/`, { password: '123456' })
        ElMessage.success('密码已重置为 123456')
    } catch (e) {
        console.error(e)
    }
}

const handlePermissions = async (row: any) => {
    permForm.user_id = row.id
    // Fetch user detail to get modules
    try {
        const userRes: any = await request.get(`/users/${row.id}/`)
        permForm.modules = userRes.modules || []
        permDialogVisible.value = true
    } catch (e) {
         console.error(e)
         ElMessage.error('获取用户权限失败')
    }
}

const submitPermissions = async () => {
    if (!permForm.user_id) return
    try {
        await request.patch(`/users/${permForm.user_id}/`, {
            modules: permForm.modules
        })
        ElMessage.success('权限分配成功')
        permDialogVisible.value = false
        fetchData()
    } catch (e) {
        console.error(e)
        ElMessage.error('权限分配失败')
    }
}

onMounted(() => {
    fetchData()
})
</script>

<style scoped>
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>
