<template>
  <div class="page-container">
    <el-card class="table-card" :body-style="{ padding: '0' }">
        <template #header>
            <div class="card-header-flex">
                <div class="header-left">
                     <h3>客户档案管理 (v2.0)</h3>
                </div>
                <div class="header-right">
                    <el-input 
                        v-model="searchQuery" 
                        placeholder="搜索客户名称/联系人/商铺号" 
                        style="width: 280px; margin-right: 16px"
                        clearable
                        @clear="handleSearch"
                        @keyup.enter="handleSearch"
                    >
                         <template #prefix>
                            <el-icon><Search /></el-icon>
                        </template>
                    </el-input>
                    <el-button type="success" icon="Download" @click="handleBatchExport" :disabled="selectedRows.length === 0">
                        批量导出 ({{ selectedRows.length }})
                    </el-button>
                    <el-button type="primary" icon="Plus" @click="openDialog">新增客户</el-button>
                     <el-button icon="Refresh" circle @click="fetchData"></el-button>
                </div>
            </div>
        </template>
        
        <el-table 
            :data="tableData" 
            style="width: 100%" 
            v-loading="loading" 
            stripe
            highlight-current-row
            @selection-change="handleSelectionChange"
        >
          <el-table-column type="selection" width="55" />
          <el-table-column prop="id" label="编号" width="80" align="center" sortable />
          <el-table-column prop="name" label="客户名称" min-width="180">
               <template #default="{ row }">
                   <div style="font-weight: 500">{{ row.name }}</div>
               </template>
          </el-table-column>
          <el-table-column prop="contact_person" label="联系人" width="120" />
          <el-table-column prop="phone" label="联系电话" width="130" />
          <el-table-column prop="project_name" label="所属项目" width="150" />
          <el-table-column prop="shop_number" label="商铺号" width="120" align="center">
              <template #default="{ row }">
                  <el-tag effect="plain" type="info">{{ row.shop_number || '-' }}</el-tag>
              </template>
          </el-table-column>
          <el-table-column prop="unit_rent_price" label="单价(元/平)" width="110" align="right">
              <template #default="{ row }">
                  <span v-if="row.unit_rent_price">¥ {{ row.unit_rent_price }}</span>
                  <span v-else class="text-muted">-</span>
              </template>
          </el-table-column>
          <el-table-column prop="contract_end" label="合同截止" width="120" sortable />
          <el-table-column prop="status" label="状态" width="100" align="center">
            <template #default="scope">
              <el-tag v-if="scope.row.status === 'active'" type="success" effect="dark">租赁中</el-tag>
              <el-tag v-else-if="scope.row.status === 'pending'" type="warning" effect="dark">待审核</el-tag>
              <el-tag v-else type="info" effect="dark">已退租</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right" align="center">
            <template #default="scope">
              <template v-if="scope.row.status === 'pending'">
                 <el-popconfirm title="确认审核通过并生成账单?" @confirm="handleApprove(scope.row)">
                    <template #reference>
                        <el-button link type="success" size="small">
                            <el-icon style="margin-right: 4px"><Check /></el-icon>审核
                        </el-button>
                    </template>
                 </el-popconfirm>
              </template>
              <el-button v-else link type="primary" size="small" @click="handleEdit(scope.row)">
                  <el-icon style="margin-right: 4px"><Edit /></el-icon>编辑
              </el-button>
              <el-button link type="info" size="small" @click="handleExport(scope.row)">
                  <el-icon style="margin-right: 4px"><Download /></el-icon>导出
              </el-button>
              <el-button link type="danger" size="small">
                  <el-icon style="margin-right: 4px"><SwitchButton /></el-icon>退租
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <div class="pagination-container">
             <el-pagination
                background
                layout="prev, pager, next"
                :total="total"
                :page-size="pageSize"
                @current-change="handlePageChange"
              />
        </div>
    </el-card>

    <!-- Dialog for Add/Edit -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="850px" top="5vh" destroy-on-close>
      <el-form :model="form" label-width="110px" :rules="rules" ref="formRef" class="custom-form">
        
        <el-tabs v-model="activeTab" type="border-card" class="custom-tabs">
            <!-- Tab 1: Basic Info -->
            <el-tab-pane label="基本信息" name="basic">
                <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="客户名称" prop="name">
                            <el-input v-model="form.name" placeholder="公司或个人名称" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="12">
                        <el-form-item label="联系人" prop="contact_person">
                            <el-input v-model="form.contact_person" />
                        </el-form-item>
                    </el-col>
                </el-row>
                <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="联系电话" prop="phone">
                            <el-input v-model="form.phone" />
                        </el-form-item>
                    </el-col>
                     <el-col :span="12">
                        <el-form-item label="客户性质">
                            <el-select v-model="form.customer_type" style="width: 100%">
                                <el-option label="公司" value="company" />
                                <el-option label="个体户" value="individual" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                </el-row>
                <el-divider content-position="left">房源信息</el-divider>
                <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="所属项目" prop="project">
                            <el-select v-model="form.project" placeholder="选择项目" style="width: 100%">
                                <el-option v-for="item in projects" :key="item.id" :label="item.name" :value="item.id" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                     <el-col :span="12">
                        <el-form-item label="所属楼宇" prop="building">
                            <el-select v-model="form.building" placeholder="选择楼宇" style="width: 100%" :disabled="!form.project">
                                <el-option v-for="item in filteredBuildings" :key="item.id" :label="item.name" :value="item.id" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                </el-row>
                 <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="商铺号" prop="shop_number">
                            <el-input v-model="form.shop_number" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="12">
                        <el-form-item label="合同面积(㎡)" prop="area">
                            <el-input-number v-model="form.area" :precision="2" :step="1" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                </el-row>
            </el-tab-pane>

            <!-- Tab 2: Contract Info -->
            <el-tab-pane label="合同条款" name="contract">
                <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="合同开始" prop="contract_start">
                            <el-date-picker v-model="form.contract_start" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="12">
                        <el-form-item label="合同结束" prop="contract_end">
                            <el-date-picker v-model="form.contract_end" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                </el-row>
                 <el-row :gutter="24">
                    <el-col :span="12">
                         <el-form-item label="免租规则">
                            <el-select v-model="form.rent_free_rule" style="width: 100%">
                                <el-option label="无" value="none" />
                                <el-option label="首月免租 (合同期首月)" value="first_month_active" />
                                <el-option label="每年首月免租" value="first_month_year" />
                                <el-option label="手动指定日期" value="manual" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                    <el-col :span="12" v-if="form.rent_free_rule === 'manual'">
                        <el-form-item label="免租日期段">
                            <div v-for="(period, index) in form.rent_free_periods" :key="index" class="rent-free-row">
                                <el-date-picker v-model="period.start_date" type="date" placeholder="开始日期" value-format="YYYY-MM-DD" style="width: 140px" />
                                <span class="separator">-</span>
                                <el-date-picker v-model="period.end_date" type="date" placeholder="结束日期" value-format="YYYY-MM-DD" style="width: 140px" />
                                <el-button type="danger" circle icon="Minus" size="small" @click="removeRentFree(index)" class="ml-2" />
                            </div>
                            <el-button type="primary" link icon="Plus" @click="addRentFree">添加段</el-button>
                        </el-form-item>
                    </el-col>
                </el-row>
                 <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="签约时间">
                             <el-date-picker v-model="form.sign_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="12">
                        <el-form-item label="违约金比例">
                             <el-input-number v-model="form.penalty_rate_percent" :precision="2" :step="0.1" :min="0" :max="100" />
                             <span style="margin-left: 10px">%</span>
                        </el-form-item>
                    </el-col>
                </el-row>
                
                <!-- 涨幅设置 -->
                <el-divider content-position="left">涨幅设置</el-divider>
                <el-row :gutter="24">
                    <el-col :span="8">
                        <el-form-item label="涨幅类型">
                            <el-select v-model="form.rent_increase_type" style="width: 100%">
                                <el-option label="无涨幅" value="none" />
                                <el-option label="百分比涨幅" value="percent" />
                                <el-option label="固定金额涨幅" value="fixed" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                    <el-col :span="8" v-if="form.rent_increase_type !== 'none'">
                        <el-form-item label="涨幅周期">
                            <el-select v-model="form.rent_increase_period" style="width: 100%">
                                <el-option label="每6个月" :value="6" />
                                <el-option label="每12个月" :value="12" />
                                <el-option label="每24个月" :value="24" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                    <el-col :span="8" v-if="form.rent_increase_type === 'percent'">
                        <el-form-item label="涨幅比例">
                            <el-input-number v-model="form.rent_increase_rate" :precision="1" :step="1" :min="0" :max="50" style="width: 100%" />
                            <span class="unit-text">%</span>
                        </el-form-item>
                    </el-col>
                    <el-col :span="8" v-if="form.rent_increase_type === 'fixed'">
                        <el-form-item label="涨幅金额">
                            <el-input-number v-model="form.rent_increase_amount" :precision="0" :step="500" :min="0" style="width: 100%" />
                            <span class="unit-text">元</span>
                        </el-form-item>
                    </el-col>
                </el-row>

                <!-- 付款时间 -->
                <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="提前通知天数">
                            <el-input-number v-model="form.advance_notice_days" :min="1" :step="1" style="width: 120px" />
                            <span class="unit-text">天 (在账单周期开始前X天发出通知)</span>
                        </el-form-item>
                    </el-col>
                </el-row>
            </el-tab-pane>

            <!-- Tab 3: Financial Info -->
            <el-tab-pane label="财务信息" name="financial">
                <el-row :gutter="24">
                    <el-col :span="8">
                        <el-form-item label="租金单价" prop="unit_rent_price">
                            <el-input-number v-model="form.unit_rent_price" :precision="2" :step="1" :min="0" style="width: 100%" />
                            <span class="unit-text">元/平/月</span>
                        </el-form-item>
                    </el-col>
                    <el-col :span="8">
                        <el-form-item label="月租金(元)" prop="monthly_rent">
                            <el-input-number v-model="form.monthly_rent" :precision="2" :step="100" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="8">
                        <el-form-item label="月物业费(元)" prop="monthly_property_fee">
                             <el-input-number v-model="form.monthly_property_fee" :precision="2" :step="100" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                </el-row>
                 <el-row :gutter="24">
                    <el-col :span="12">
                        <el-form-item label="履约保证金">
                            <el-input-number v-model="form.contract_bond" :precision="2" :step="1000" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                    <el-col :span="12">
                        <el-form-item label="装修保证金">
                             <el-input-number v-model="form.decoration_bond" :precision="2" :step="1000" style="width: 100%" />
                        </el-form-item>
                    </el-col>
                </el-row>
                <el-divider content-position="left">支付与发票</el-divider>
                <el-row :gutter="24">
                    <el-col :span="12">
                         <el-form-item label="缴费周期">
                            <el-select v-model="form.payment_frequency" style="width: 100%">
                                <el-option label="月付" value="month" />
                                <el-option label="季付" value="quarter" />
                                <el-option label="半年付" value="half_year" />
                                <el-option label="年付" value="year" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                     <el-col :span="12">
                         <el-form-item label="支付方式">
                            <el-select v-model="form.payment_method" style="width: 100%">
                                <el-option label="银行汇款" value="bank" />
                                <el-option label="现金" value="cash" />
                                <el-option label="其他" value="other" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                </el-row>
                 <el-row :gutter="24">
                    <el-col :span="16">
                         <el-form-item label="票据类型">
                            <el-select v-model="form.billing_doc_type" style="width: 100%">
                                <el-option label="专用发票" value="invoice_special" />
                                <el-option label="普通发票" value="invoice_common" />
                                <el-option label="收据" value="receipt" />
                                <el-option label="不需要" value="none" />
                            </el-select>
                        </el-form-item>
                    </el-col>
                </el-row>
            </el-tab-pane>
        </el-tabs>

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
import { ref, reactive, onMounted, computed } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const pageSize = ref(10)
const searchQuery = ref('')
const selectedRows = ref<any[]>([])

const dialogVisible = ref(false)
const dialogTitle = ref('新增客户')
const activeTab = ref('basic')
const formRef = ref()
const projects = ref<any[]>([])
const buildings = ref<any[]>([])

const form = reactive({
    id: null,
    name: '',
    contact_person: '',
    phone: '',
    customer_type: 'company',  // 公司/个体户
    
    project: null,
    building: null,
    shop_number: '',
    area: 0,
    
    contract_start: '',
    contract_end: '',
    sign_date: '',
    
    // Multiple periods
    rent_free_periods: [] as any[],
    
    penalty_rate_percent: 0.1, // Front end helper
    
    unit_rent_price: 0,
    monthly_rent: 0,
    monthly_property_fee: 0,
    contract_bond: 0,
    decoration_bond: 0,
    
    // Rent Increase (涨幅)
    rent_increase_type: 'none',  // none/percent/fixed
    rent_increase_period: 12,    // 涨幅周期(月)
    rent_increase_rate: 0,       // 百分比涨幅
    rent_increase_amount: 0,     // 固定金额涨幅
    
    payment_frequency: 'quarter',
    payment_method: 'bank',
    advance_notice_days: 1,      // 提前通知天数
    billing_doc_type: 'none',
    rent_free_rule: 'none',
    
    status: 'active'
})

// Optional rules
const rules = {
    // validations removed
}

const filteredBuildings = computed(() => {
    if (!form.project) return []
    return buildings.value.filter((b: any) => b.project === form.project)
})

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {}
    if (searchQuery.value) params.search = searchQuery.value
    
    const res: any = await request.get('/business/customers/', { params })
    if (Array.isArray(res)) {
        tableData.value = res
        total.value = res.length
    } else {
        tableData.value = res.results
        total.value = res.count
    }
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
    fetchData()
}

const handlePageChange = (_val: number) => {
    // In real pagination, pass page=val to API
    fetchData()
}

const fetchOptions = async () => {
    try {
        const pRes: any = await request.get('/settings/projects/')
        projects.value = Array.isArray(pRes) ? pRes : pRes.results
        
        const bRes: any = await request.get('/settings/buildings/')
        buildings.value = Array.isArray(bRes) ? bRes : bRes.results
    } catch (error) {
        console.error(error)
    }
}

const addRentFree = () => {
    form.rent_free_periods.push({ start_date: '', end_date: '' })
}
const removeRentFree = (index: number) => {
    form.rent_free_periods.splice(index, 1)
}

const openDialog = () => {
    dialogTitle.value = '新增客户'
    dialogVisible.value = true
    activeTab.value = 'basic'
    Object.assign(form, {
        id: null,
        name: '',
        contact_person: '',
        phone: '',
        email: '',
        project: null,
        building: null,
        shop_number: '',
        area: 0,
        contract_start: '',
        contract_end: '',
        sign_date: '',
        rent_free_periods: [],
        penalty_rate_percent: 0.1,
        monthly_rent: 0,
        monthly_property_fee: 0,
        contract_bond: 0,
        decoration_bond: 0,
        payment_frequency: 'quarter',
        payment_method: 'bank',
        billing_doc_type: 'none',
        rent_free_rule: 'none',
        status: 'active'
    })
    if (projects.value.length === 0) fetchOptions()
}

const handleEdit = (row: any) => {
    dialogTitle.value = '编辑客户信息'
    
    // Create a copy to manipulate before reactivity
    const processRow = { ...row }
    
    // Fix: Parse string numbers to actual numbers for ElInputNumber
    const numberFields = [
        'area', 'unit_rent_price', 'monthly_rent', 'monthly_property_fee', 
        'contract_bond', 'decoration_bond', 'rent_increase_rate',
        'rent_increase_amount', 'penalty_rate_percent',
        'advance_notice_days', 'rent_increase_period'
    ]
    
    numberFields.forEach(key => {
        if (processRow[key] !== null && processRow[key] !== undefined) {
             // Handle penalty_rate_percent special case if it exists in row?
             // Actually row has penalty_rate, form has penalty_rate_percent.
             // Special handling for normal fields:
             if (key !== 'penalty_rate_percent') {
                 const originalVal = processRow[key]
                 processRow[key] = parseFloat(Number(originalVal).toFixed(2))
             }
        }
    })
    
    // Special handling for penalty_rate -> penalty_rate_percent
    if (row.penalty_rate) {
        processRow.penalty_rate_percent = parseFloat((row.penalty_rate * 100).toFixed(2))
    }

    // Now assign to form to trigger reactivity with correct types
    Object.assign(form, processRow)
    dialogVisible.value = true
}

const handleApprove = async (row: any) => {
    try {
        await request.post(`/business/customers/${row.id}/approve/`)
        ElMessage.success('审核通过，账单已生成')
        fetchData()
    } catch (e) {
        console.error(e)
    }
}

const submitForm = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid: boolean) => {
        if (valid) {
            try {
                const payload: any = { ...form }
                // Fix: Limit penalty_rate to 4 decimal places as per backend model
                payload.penalty_rate = (form.penalty_rate_percent / 100).toFixed(4)
                
                // Handle empty string for email (set to null)
                if (payload.email === '') payload.email = null

                // Handle empty dates
                if (!payload.contract_start) payload.contract_start = null
                if (!payload.contract_end) payload.contract_end = null
                if (!payload.sign_date) payload.sign_date = null
                
                if (form.id) {
                    await request.put(`/business/customers/${form.id}/`, payload)
                    ElMessage.success('更新成功')
                } else {
                    if (!payload.id) delete payload.id
                    await request.post('/business/customers/', payload)
                    ElMessage.success('创建成功')
                }
                dialogVisible.value = false
                fetchData()
            } catch (error: any) {
                console.error(error)
            }
        }
    })
}

// 导出单个客户资料卡
const handleExport = (row: any) => {
    const token = localStorage.getItem('token')
    const BACKEND_URL = 'http://localhost:8000'
    const url = `${BACKEND_URL}/api/business/customers/${row.id}/export_document/?token=${token}`
    window.location.href = url
}

// 表格选择变化
const handleSelectionChange = (selection: any[]) => {
    selectedRows.value = selection
}

// 批量导出
const handleBatchExport = async () => {
    if (selectedRows.value.length === 0) {
        ElMessage.warning('请先选择要导出的客户')
        return
    }
    
    const token = localStorage.getItem('token')
    const customer_ids = selectedRows.value.map((row: any) => row.id)
    const BACKEND_URL = 'http://localhost:8000'
    
    // Create a hidden form to trigger native browser download
    // This allows the browser to handle the Content-Disposition header correctly
    const form = document.createElement('form')
    form.method = 'POST'
    form.action = `${BACKEND_URL}/api/business/customers/batch_export/`
    form.style.display = 'none' // Hidden
    
    // Add token
    const tokenInput = document.createElement('input')
    tokenInput.type = 'hidden'
    tokenInput.name = 'token'
    tokenInput.value = token || ''
    form.appendChild(tokenInput)
    
    // Add customer_ids as comma-separated string
    const idsInput = document.createElement('input')
    idsInput.type = 'hidden'
    idsInput.name = 'customer_ids'
    idsInput.value = customer_ids.join(',')
    form.appendChild(idsInput)
    
    document.body.appendChild(form)
    
    // Submit
    form.submit()
    
    // Cleanup
    // Note: We can remove it immediately as submit is synchronous-like for form construction
    // but better to timeout slightly or just remove.
    // However, since it's a main frame navigation (or download), removing it immediately is fine.
    // If it was a target=_blank it would be safer.
    // Native download usually stays on page, but let's check.
    // Actually, submitting to current window with a download response keeps the page.
    setTimeout(() => {
        document.body.removeChild(form)
    }, 1000)
    
    ElMessage.success(`正在打包导出 ${selectedRows.value.length} 个客户资料...`)
}

onMounted(() => {
  fetchData()
  fetchOptions()
})
</script>

<style scoped>
.header-right {
    display: flex;
    align-items: center;
}

.table-card :deep(.el-card__header) {
    padding: 16px 20px;
}

.pagination-container {
    padding: 16px;
    display: flex;
    justify-content: flex-end;
}

.rent-free-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}
.separator {
    color: var(--text-secondary);
}
.ml-2 {
    margin-left: 8px;
}
.unit-text {
    margin-left: 8px;
    color: #909399;
    font-size: 12px;
}
.text-muted {
    color: #c0c4cc;
}
</style>
