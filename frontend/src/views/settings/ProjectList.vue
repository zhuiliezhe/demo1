<template>
  <div class="page-container">
    <div class="header-actions">
      <h3>项目参数配置</h3>
      <el-button type="primary" icon="Plus" @click="openDialog">新增项目</el-button>
    </div>

    <el-table :data="tableData" border style="width: 100%" v-loading="loading">
      <el-table-column prop="id" label="编号" width="60" />
      <el-table-column prop="code" label="项目代码" width="120" />
      <el-table-column prop="name" label="项目名称" />
      <el-table-column prop="payee_name" label="收款单位名称" />
      <el-table-column prop="payee_account" label="收款账号" />
      <el-table-column prop="bank_name" label="开户行" width="150" />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="scope">
          <el-button link type="primary" size="small" @click="handleEdit(scope.row)">编辑</el-button>
          <el-button link type="danger" size="small" @click="handleDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Dialog for Add/Edit -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" label-width="120px" :rules="rules" ref="formRef">
        <el-form-item label="项目代码" prop="code">
            <el-input v-model="form.code" placeholder="如 P001" />
        </el-form-item>
        <el-form-item label="项目名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="收款单位" prop="payee_name">
            <el-input v-model="form.payee_name" />
        </el-form-item>
        <el-form-item label="收款账号" prop="payee_account">
            <el-input v-model="form.payee_account" />
        </el-form-item>
        <el-form-item label="开户银行" prop="bank_name">
             <el-input v-model="form.bank_name" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import request from '../../utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增项目')
const formRef = ref()

const form = reactive({
    id: undefined,
    code: '',
    name: '',
    payee_name: '',
    payee_account: '',
    bank_name: ''
})

const rules = {
    code: [{ required: true, message: '请输入项目代码', trigger: 'blur' }],
    name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
    payee_name: [{ required: true, message: '请输入收款单位', trigger: 'blur' }]
}

const fetchData = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/settings/projects/')
        // DRF generic viewset returns array directly or paginated
        // Based on previous files, it seems to return array directly or within results
        tableData.value = Array.isArray(res) ? res : res.results
    } catch (error) {
        console.error(error)
    } finally {
        loading.value = false
    }
}

const openDialog = () => {
    dialogTitle.value = '新增项目'
    dialogVisible.value = true
    form.id = undefined
    form.code = ''
    form.name = ''
    form.payee_name = ''
    form.payee_account = ''
    form.bank_name = ''
    if(formRef.value) formRef.value.resetFields()
}

const handleEdit = (row: any) => {
    dialogTitle.value = '编辑项目信息'
    dialogVisible.value = true
    Object.assign(form, row)
}

const submitForm = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid: boolean) => {
        if (valid) {
            try {
                if (form.id) {
                    await request.put(`/settings/projects/${form.id}/`, form)
                    ElMessage.success('更新成功')
                } else {
                    await request.post('/settings/projects/', form)
                    ElMessage.success('创建成功')
                }
                dialogVisible.value = false
                fetchData()
            } catch (e) {
                console.error(e)
            }
        }
    })
}

const handleDelete = async (row: any) => {
    try {
        await ElMessageBox.confirm('确认删除该项目？相关的客户和账单可能受影响。', '警告', {
            type: 'warning'
        })
        await request.delete(`/settings/projects/${row.id}/`)
        ElMessage.success('删除成功')
        fetchData()
    } catch (e) {
        // Cancel
    }
}

onMounted(() => {
    fetchData()
})
</script>
