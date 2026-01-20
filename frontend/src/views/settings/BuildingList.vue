<template>
  <div class="page-container">
    <div class="header-actions">
      <h3>楼宇管理</h3>
      <el-button type="primary" icon="Plus" @click="openDialog">新增楼宇</el-button>
    </div>

    <el-table :data="tableData" border style="width: 100%" v-loading="loading">
      <el-table-column prop="id" label="编号" width="60" />
      <el-table-column prop="code" label="楼宇代码" width="120" />
      <el-table-column prop="name" label="楼宇名称" />
      <el-table-column prop="project_name" label="所属项目" />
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
        <el-form-item label="所属项目" prop="project">
             <el-select v-model="form.project" placeholder="请选择项目">
                <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
             </el-select>
        </el-form-item>
        <el-form-item label="楼宇代码" prop="code">
            <el-input v-model="form.code" placeholder="如 B1" />
        </el-form-item>
        <el-form-item label="楼宇名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入楼宇名称" />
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
const projects = ref<any[]>([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增楼宇')
const formRef = ref()

const form = reactive({
    id: undefined,
    code: '',
    name: '',
    project: undefined
})

const rules = {
    code: [{ required: true, message: '请输入楼宇代码', trigger: 'blur' }],
    name: [{ required: true, message: '请输入楼宇名称', trigger: 'blur' }],
    project: [{ required: true, message: '请选择所属项目', trigger: 'change' }]
}

const fetchData = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/settings/buildings/')
        tableData.value = Array.isArray(res) ? res : res.results
    } catch (error) {
        console.error(error)
    } finally {
        loading.value = false
    }
}

const fetchProjects = async () => {
    try {
        const res: any = await request.get('/settings/projects/')
        projects.value = Array.isArray(res) ? res : res.results
    } catch (error) {
        console.error(error)
    }
}

const openDialog = () => {
    dialogTitle.value = '新增楼宇'
    dialogVisible.value = true
    form.id = undefined
    form.code = ''
    form.name = ''
    form.project = undefined
    if(formRef.value) formRef.value.resetFields()
}

const handleEdit = (row: any) => {
    dialogTitle.value = '编辑楼宇信息'
    dialogVisible.value = true
    Object.assign(form, row)
}

const submitForm = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid: boolean) => {
        if (valid) {
            try {
                if (form.id) {
                    await request.put(`/settings/buildings/${form.id}/`, form)
                    ElMessage.success('更新成功')
                } else {
                    await request.post('/settings/buildings/', form)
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
        await ElMessageBox.confirm('确认删除该楼宇？', '警告', {
            type: 'warning'
        })
        await request.delete(`/settings/buildings/${row.id}/`)
        ElMessage.success('删除成功')
        fetchData()
    } catch (e) {
        // Cancel
    }
}

onMounted(() => {
    fetchData()
    fetchProjects()
})
</script>
