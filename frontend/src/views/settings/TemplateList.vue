<template>
  <div class="page-container">
    <div class="header-actions">
      <h3>模版文件管理</h3>
      <el-button type="primary" icon="Upload" @click="openDialog">上传模版</el-button>
    </div>

    <el-table :data="tableData" border style="width: 100%" v-loading="loading">
      <el-table-column prop="type" label="模版类型" width="180">
        <template #default="scope">
          <el-tag>{{ getTypeName(scope.row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="name" label="模版名称" min-width="150" />
      <el-table-column prop="file_path" label="文件路径" show-overflow-tooltip />
      <el-table-column prop="created_at" label="上传时间" width="180" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEditName(scope.row)">重命名</el-button>
            <el-popconfirm title="确定删除该模版吗？" @confirm="handleDelete(scope.row)">
                <template #reference>
                    <el-button link type="danger" size="small">删除</el-button>
                </template>
            </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- Upload Dialog -->
    <el-dialog v-model="dialogVisible" title="上传模版" width="500px">
      <el-form :model="form" label-width="120px" ref="formRef">
        <el-form-item label="模版类型" required>
            <el-select v-model="form.type" placeholder="请选择类型">
                <el-option label="租金缴费通知单" :value="1" />
                <el-option label="物业费缴费通知单" :value="2" />
                <el-option label="租金违约情况告知书" :value="3" />
                <el-option label="物业费违约情况告知书" :value="4" />
                <el-option label="租金违约金通知单" :value="5" />
                <el-option label="物业费违约金通知单" :value="6" />
                <el-option label="客户资料卡" :value="7" />
            </el-select>
        </el-form-item>
        <el-form-item label="模版名称">
            <el-input v-model="form.name" placeholder="如果不填，默认使用文件名" />
        </el-form-item>
        <el-form-item label="模版文件" required>
             <el-upload
                ref="uploadRef"
                class="upload-demo"
                action="#"
                :auto-upload="false"
                :limit="1"
                :on-change="handleFileChange"
                :on-remove="handleRemove"
                accept=".doc,.docx,.xls,.xlsx"
             >
                <el-button type="primary">点击选择文件</el-button>
                <template #tip>
                  <div class="el-upload__tip">
                    支持 doc/docx/xls/xlsx 文件
                  </div>
                </template>
              </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitUpload" :loading="uploading">确定上传</el-button>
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
const uploading = ref(false)
const fileToUpload = ref(null)
const uploadRef = ref() // Reference to el-upload

const form = reactive({
    type: 1,
    name: ''
})

const getTypeName = (type: number) => {
    const map: any = {
        1: '租金缴费通知单',
        2: '物业费缴费通知单',
        3: '租金违约情况告知书',
        4: '物业费违约情况告知书',
        5: '租金违约金通知单',
        6: '物业费违约金通知单',
        7: '客户资料卡'
    }
    return map[type] || '未知'
}

const fetchData = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/settings/templates/')
        tableData.value = Array.isArray(res) ? res : res.results
    } catch (e) {
        console.error(e)
    } finally {
        loading.value = false
    }
}

const openDialog = () => {
    dialogVisible.value = true
    form.type = 1
    form.name = ''
    fileToUpload.value = null
    if (uploadRef.value) {
        uploadRef.value.clearFiles()
    }
}

const handleFileChange = (file: any) => {
    fileToUpload.value = file.raw
    // Auto-fill name if empty
    if (!form.name && file.name) {
        form.name = file.name
    }
}

const handleRemove = () => {
    fileToUpload.value = null
}

const submitUpload = async () => {
    if (!fileToUpload.value) {
        ElMessage.warning('请选择文件')
        return
    }
    uploading.value = true
    try {
        const formData = new FormData()
        formData.append('type', form.type.toString())
        formData.append('file_path', fileToUpload.value)
        if (form.name) {
             formData.append('name', form.name)
        }

        await request.post('/settings/templates/', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        })
        ElMessage.success('上传成功')
        dialogVisible.value = false
        fetchData()
    } catch (e) {
        console.error(e)
    } finally {
        uploading.value = false
    }
}

const handleEditName = (row: any) => {
    ElMessageBox.prompt('请输入新的模版名称', '重命名', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputValue: row.name
    }).then(async ({ value }) => {
        try {
            await request.patch(`/settings/templates/${row.id}/`, { name: value })
            ElMessage.success('更新成功')
            fetchData()
        } catch (e) {
            console.error(e)
        }
    }).catch(() => {})
}

const handleDelete = async (row: any) => {
     try {
        await request.delete(`/settings/templates/${row.id}/`)
        ElMessage.success('删除成功')
        fetchData()
    } catch (e) {
        console.error(e)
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
