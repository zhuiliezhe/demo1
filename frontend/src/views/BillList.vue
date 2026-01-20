<template>
  <div class="page-container">
    <el-card class="table-card" :body-style="{ padding: '0' }">
        <template #header>
            <div class="card-header-flex">
                <div class="header-left">
                     <h3>账单管理</h3>
                </div>
                <div class="header-right">
                    <el-select v-model="filters.status" placeholder="状态筛选" clearable style="width: 140px; margin-right: 12px" @change="fetchData">
                        <el-option label="待通知" value="pending_notify" />
                        <el-option label="待支付" value="pending_pay" />
                        <el-option label="已逾期" value="overdue" />
                        <el-option label="已发违约告知" value="breach_notified" />
                        <el-option label="已发违约金通知" value="penalty_notified" />
                        <el-option label="已支付" value="paid" />
                     </el-select>
                    <el-button type="primary" icon="Plus" @click="openDialog">新增账单</el-button>
                    <el-button icon="Download" @click="handleExport">导出</el-button>
                    <el-button icon="Refresh" circle @click="fetchData"></el-button>
                </div>
            </div>
        </template>

        <el-tabs v-model="activeTab" type="card" class="demo-tabs" @tab-change="handleTabChange">
            <el-tab-pane label="租金账单" name="rent"></el-tab-pane>
            <el-tab-pane label="物业费账单" name="property"></el-tab-pane>
        </el-tabs>
        
        <el-table 
            :data="tableData" 
            style="width: 100%" 
            v-loading="loading"
            stripe
            highlight-current-row
        >
          <el-table-column prop="id" label="单号" width="80" align="center" sortable />
          <el-table-column prop="customer_name" label="客户名称" min-width="180">
              <template #default="{ row }">
                 <span style="font-weight: 500">{{ row.customer_name }}</span>
              </template>
          </el-table-column>
          <el-table-column prop="bill_type" label="类型" width="100" align="center">
             <template #default="scope">
                 <el-tag :type="scope.row.bill_type === 'rent' ? 'primary' : 'warning'" size="small" effect="light">
                     {{ scope.row.bill_type === 'rent' ? '租金' : '物业费' }}
                 </el-tag>
             </template>
          </el-table-column>
          <el-table-column prop="period_start" label="账单周期" width="220" align="center">
              <template #default="scope">
                  <span class="text-secondary">{{ scope.row.period_start }} ~ {{ scope.row.period_end }}</span>
              </template>
          </el-table-column>
          <el-table-column prop="amount_total" label="金额(元)" width="140" align="right">
              <template #default="scope">
                  <span style="font-weight: 600">¥ {{ scope.row.amount_total }}</span>
              </template>
          </el-table-column>
          <el-table-column prop="deadline_date" label="截止日期" width="120" sortable>
              <template #default="scope">
                  <span :class="{'text-danger': isOverdue(scope.row)}">{{ scope.row.deadline_date }}</span>
              </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="110" align="center">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" effect="dark">
                {{ formatStatus(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="已付(元)" width="120" align="right">
              <template #default="scope">
                  <span class="text-success">{{ scope.row.amount_paid }}</span>
              </template>
          </el-table-column>
          <el-table-column label="操作" width="250" fixed="right" align="center">
            <template #default="scope">
              <div class="action-buttons">
                  <el-button 
                    v-if="scope.row.status !== 'paid'" 
                    link type="success" size="small" 
                    @click="openPaymentDialog(scope.row)">
                    缴纳
                  </el-button>
                  
                  <el-dropdown trigger="click" @command="(cmd: string) => handleAction(scope.row, cmd)">
                    <span class="el-dropdown-link">
                      生成文档<el-icon class="el-icon--right"><arrow-down /></el-icon>
                    </span>
                    <template #dropdown>
                      <el-dropdown-menu>
                        <el-dropdown-item command="rent_notice" v-if="scope.row.bill_type === 'rent'">租金缴费通知单</el-dropdown-item>
                        <el-dropdown-item command="property_notice" v-if="scope.row.bill_type === 'property'">物业费缴费通知单</el-dropdown-item>
                        
                        <el-dropdown-item command="rent_breach" divided v-if="scope.row.bill_type === 'rent'">租金违约情况告知书</el-dropdown-item>
                        <el-dropdown-item command="property_breach" v-if="scope.row.bill_type === 'property'">物业费违约情况告知书</el-dropdown-item>
                        
                        <el-dropdown-item command="rent_penalty" divided v-if="scope.row.bill_type === 'rent'">租金违约金通知单</el-dropdown-item>
                        <el-dropdown-item command="property_penalty" v-if="scope.row.bill_type === 'property'">物业费违约金通知单</el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>
              </div>
            </template>
          </el-table-column>
        </el-table>
        
        <div class="pagination-container">
            <!-- Mock Pagination -->
            <el-pagination background layout="prev, pager, next" :total="tableData.length" />
        </div>
    </el-card>

    <!-- Dialog for New Bill -->
    <el-dialog v-model="dialogVisible" title="新增账单" width="550px">
      <el-form :model="form" label-width="100px" :rules="rules" ref="formRef" class="custom-form">
        <el-form-item prop="customer">
           <template #label>选择客户</template>
           <el-select v-model="form.customer" placeholder="请选择客户" filterable style="width: 100%">
              <el-option v-for="c in customers" :key="c.id" :label="c.name" :value="c.id" />
           </el-select>
        </el-form-item>
        <el-form-item prop="bill_type">
            <template #label>费用类型</template>
            <el-radio-group v-model="form.bill_type">
                <el-radio-button value="rent">租金</el-radio-button>
                <el-radio-button value="property">物业费</el-radio-button>
            </el-radio-group>
        </el-form-item>
        <el-form-item prop="period_start">
             <template #label>账单周期</template>
             <div class="flex gap-2">
                 <el-date-picker
                    v-model="form.period_start"
                    type="date"
                    placeholder="开始日期"
                    value-format="YYYY-MM-DD"
                    style="width: 100%"
                 />
                 <span class="text-gray">-</span>
                 <el-date-picker
                    v-model="form.period_end"
                    type="date"
                    placeholder="结束日期"
                    value-format="YYYY-MM-DD"
                    style="width: 100%"
                 />
             </div>
        </el-form-item>
        <el-form-item prop="amount_total">
            <template #label>账单金额</template>
            <el-input-number v-model="form.amount_total" :precision="2" :step="100" style="width: 100%" />
        </el-form-item>
        <el-form-item prop="deadline_date">
             <template #label>缴费截止</template>
             <el-date-picker
                v-model="form.deadline_date"
                type="date"
                placeholder="选择截止日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
             />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定创建</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- Document Generation Dialog -->
    <el-dialog v-model="genDialogVisible" title="生成文档 (v2.0)" width="450px">
        <el-form :model="genForm" label-width="100px">
            <el-form-item label="文档类型" for="doc-type-input">
                <el-input id="doc-type-input" v-model="genForm.doc_type_name" readonly />
            </el-form-item>
            
            <el-form-item label="生成格式" role="group" aria-labelledby="format-label">
                <span id="format-label" style="display:none">生成格式</span>
                <el-radio-group v-model="genForm.file_format">
                    <el-radio value="docx">Word文档 (.docx)</el-radio>
                    <el-radio value="pdf">PDF文档 (.pdf)</el-radio>
                </el-radio-group>
            </el-form-item>
        </el-form>
        <template #footer>
            <span class="dialog-footer">
                <el-button @click="genDialogVisible = false">取消</el-button>
                <el-button type="info" @click="confirmGeneration(true)" :loading="genLoading">预览内容</el-button>
                <el-button type="primary" @click="confirmGeneration(false)" :loading="genLoading">直接下载</el-button>
            </span>
        </template>
    </el-dialog>

    <!-- Payment Dialog -->
    <el-dialog v-model="payDialogVisible" title="缴纳费用" width="500px">
        <el-form label-width="100px">
            <div class="payment-info">
                <div class="info-row">
                    <span class="label">账单总额:</span>
                    <span class="value">¥ {{ payForm.amount_total }}</span>
                </div>
                <div class="info-row">
                    <span class="label">已付金额:</span>
                    <span class="value">¥ {{ payForm.amount_paid }}</span>
                </div>
                <div class="info-row">
                    <span class="label">剩余应付:</span>
                    <span class="value text-danger">¥ {{ (payForm.amount_total - payForm.amount_paid).toFixed(2) }}</span>
                </div>
            </div>
            <el-form-item required>
                <template #label>缴款日期</template>
                <el-date-picker
                    v-model="payForm.payment_date"
                    type="date"
                    placeholder="选择缴款日期"
                    value-format="YYYY-MM-DD"
                    style="width: 100%"
                />
            </el-form-item>
             <el-form-item>
                <template #label>本次缴纳</template>
                <el-input-number v-model="payForm.payment_amount" :precision="2" :step="100" style="width: 100%" />
            </el-form-item>
            <el-form-item>
                <template #label>备注</template>
                <el-input v-model="payForm.remark" type="textarea" placeholder="可选，输入备注信息" />
            </el-form-item>
        </el-form>
        <template #footer>
             <span class="dialog-footer">
                <el-button @click="payDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="confirmPayment">确定缴纳</el-button>
            </span>
        </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const loading = ref(false)
const tableData = ref([])
const activeTab = ref('rent')
const filters = reactive({
    status: '',
    bill_type: 'rent'
})

// New Bill Logic
const dialogVisible = ref(false)
const customers = ref<any[]>([])
const formRef = ref()
const form = reactive({
    customer: null,
    bill_type: 'rent',
    period_start: '',
    period_end: '',
    amount_total: 0,
    deadline_date: ''
})

// Watch customer selection to auto-fill defaults
watch(() => form.customer, (newVal: any) => {
    if (!newVal) return
    const customer = customers.value.find(c => c.id === newVal)
    if (!customer) return

    // Default to rent for this simple logic
    const amount = form.bill_type === 'rent' ? customer.monthly_rent : customer.monthly_property_fee
    
    // Auto-calculate period (start from contract start or next_rent_date)
    // For manual creation, we might default to "now" or contract_start
    // Let's default to a standard period from now for convenience, or contract start if new
    // Simplification: just auto-fill amount for 3 months (Quarterly default)
    
    form.amount_total = (Number(amount) || 0) * 3 
    
    // Suggest period: today to +3 months
    const today = dayjs()
    form.period_start = today.format('YYYY-MM-DD')
    form.period_end = today.add(3, 'month').subtract(1, 'day').format('YYYY-MM-DD')
    form.deadline_date = today.add(7, 'day').format('YYYY-MM-DD')
})

// Generation Dialog Removed

// Payment Dialog
const payDialogVisible = ref(false)
const payForm = reactive({
    id: 0,
    amount_total: 0,
    amount_paid: 0,
    payment_amount: 0,
    payment_date: '',
    remark: ''
})

const rules = {
    customer: [{ required: true, message: '请选择客户', trigger: 'change' }],
    amount_total: [{ required: true, message: '请输入金额', trigger: 'blur' }],
    deadline_date: [{ required: true, message: '请选择截止日期', trigger: 'change' }]
}

const fetchData = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/business/bills/', { params: filters })
        tableData.value = Array.isArray(res) ? res : res.results
    } catch (error: any) {
        console.error(error)
    } finally {
        loading.value = false
    }
}

const fetchCustomers = async () => {
    try {
        const res: any = await request.get('/business/customers/')
        customers.value = Array.isArray(res) ? res : res.results
    } catch (e) {
        console.error(e)
    }
}

const openDialog = () => {
    dialogVisible.value = true
    // Reset
    form.customer = null
    form.bill_type = 'rent'
    form.period_start = ''
    form.period_end = ''
    form.amount_total = 0
    form.deadline_date = ''
    if (customers.value.length === 0) fetchCustomers()
}

const submitForm = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid: boolean) => {
        if (valid) {
            try {
                await request.post('/business/bills/', form)
                ElMessage.success('创建成功')
                dialogVisible.value = false
                fetchData()
            } catch (e) {
                console.error(e)
            }
        }
    })
}

// ... existing helpers ...
const getStatusType = (status: string) => {
    switch(status) {
        case 'paid': return 'success'
        case 'overdue': return 'danger'
        case 'breach_notified': return 'danger'
        case 'penalty_notified': return 'danger'
        case 'pending_notify': return 'info'
        case 'pending_pay': return 'warning'
        default: return 'warning'
    }
}

const formatStatus = (status: string) => {
    const map: any = {
        'paid': '已支付',
        'overdue': '已逾期',
        'breach_notified': '已发违约告知',
        'penalty_notified': '已发违约金通知',
        'pending_notify': '待通知',
        'pending_pay': '待支付',
        'bad_debt': '坏账'
    }
    return map[status] || status
}

const isOverdue = (row: any) => {
    return row.status !== 'paid' && dayjs().isAfter(dayjs(row.deadline_date))
}

const handleTabChange = (name: any) => {
    filters.bill_type = name
    fetchData()
}

const openPaymentDialog = (row: any) => {
    payDialogVisible.value = true
    payForm.id = row.id
    payForm.amount_total = Number(row.amount_total)
    payForm.amount_paid = Number(row.amount_paid)
    // Default to remaining
    payForm.payment_amount = payForm.amount_total - payForm.amount_paid
}

// Generation Dialog
const genDialogVisible = ref(false)
const genLoading = ref(false)
const genForm = reactive({
    bill_id: null,
    doc_type: '',
    doc_type_name: '',
    template_id: null as any,
    file_format: 'docx',
    template_list: [] as any[]
})

const handleAction = async (row: any, docType: string) => {
    // 1. Map docType to code/name
    const docTypeMap: any = {
        'rent_notice': { code: 1, name: '租金缴费通知单' },
        'property_notice': { code: 2, name: '物业费通知单' },
        'rent_breach': { code: 3, name: '租金违约情况告知书' },
        'property_breach': { code: 4, name: '物业费违约情况告知书' },
        'rent_penalty': { code: 5, name: '租金违约金通知单' },
        'property_penalty': { code: 6, name: '物业费违约金通知单' }
    }
    
    const info = docTypeMap[docType] || { code: 1, name: '未知文档' }
    
    // 2. Fetch templates
    try {
        const res: any = await request.get('/settings/templates/')
        const all = Array.isArray(res) ? res : res.results
        // Filter by type code
        const valid = all.filter((t: any) => t.type === info.code)
        
        genForm.bill_id = row.id
        genForm.doc_type = docType
        genForm.doc_type_name = info.name
        genForm.template_list = valid
        genForm.template_id = valid.length > 0 ? valid[0].id : null
        genForm.file_format = 'docx' // Default to Word
        
        genDialogVisible.value = true
        
    } catch (e) {
        console.error(e)
        ElMessage.error('无法加载模版')
    }
}

/**
 * 使用 window.location 直接下载 - 最可靠的浏览器下载方法
 * 浏览器会自动处理 Content-Disposition 头并使用正确的文件名
 */
const confirmGeneration = (isPreview: boolean = false) => {
    genLoading.value = true;
    const token = localStorage.getItem('token');
    
    // 构建下载 URL - 直接指向后端
    const BACKEND_URL = 'http://localhost:8000';
    const params = new URLSearchParams({
        doc_type: genForm.doc_type,
        template_id: genForm.template_id || '',
        doc_format: genForm.file_format,
        token: token || ''
    }).toString();
    const url = `${BACKEND_URL}/api/business/bills/${genForm.bill_id}/generate_document/?${params}`;
    
    // 无论是预览还是下载，都使用同样的方式
    // 对于 PDF 预览使用新标签页，对于下载则直接跳转
    if (isPreview && genForm.file_format === 'pdf') {
        window.open(url, '_blank');
    } else {
        // 直接使用 window.location 触发下载
        // 浏览器会自动读取 Content-Disposition: attachment 并保存文件
        window.location.href = url;
    }
    
    // 关闭弹窗和加载状态
    setTimeout(() => {
        genLoading.value = false;
        genDialogVisible.value = false;
        ElMessage.success('文档已开始下载');
    }, 500);
}

// Interface for strict typing
interface PaymentRecordForm {
  bill_id: number;
  payment_date: string;
  amount: number;
  payment_type: string;
  remark?: string;
}

const confirmPayment = async () => {
    // 1. Validate Form Inputs
    if (!payForm.payment_date) {
        ElMessage.warning('请选择缴款日期')
        return
    }
    if (!payForm.payment_amount || Number(payForm.payment_amount) <= 0) {
        ElMessage.warning('请输入有效的缴纳金额')
        return
    }
    if (!payForm.id) {
        ElMessage.error('系统错误：无效的账单ID')
        return
    }

    try {
        // 2. Construct Payload with strict types
        const payload: PaymentRecordForm = {
            bill_id: Number(payForm.id),
            payment_date: dayjs(payForm.payment_date).format('YYYY-MM-DD'),
            amount: Number(payForm.payment_amount),
            // Logic for payment type
            payment_type: Number(payForm.payment_amount) >= (payForm.amount_total - payForm.amount_paid - 0.05) ? 'full' : 'partial',
            remark: String(payForm.remark || '')
        }
        
        // 3. Send Request
        await request.post('/business/payment-records/', payload)
        
        ElMessage.success('缴款记录创建成功')
        payDialogVisible.value = false
        fetchData()
    } catch (e: any) {
        // 4. Enhanced Error Handling
        console.error('Payment Error:', e)
        let msg = '缴款记录创建失败'
        if (e.response && e.response.data) {
             const data = e.response.data
             if (Array.isArray(data)) {
                 msg = data[0]
             } else if (typeof data === 'object') {
                 // Prioritize 'non_field_errors' or specific fields
                 if (data.non_field_errors) {
                     msg = String(data.non_field_errors[0])
                 } else {
                     const values = Object.values(data)
                     if (values.length > 0) msg = String(values[0])
                 }
             }
        }
        ElMessage.error(msg)
    }
}

const handleExport = () => {
    const token = localStorage.getItem('token');
    
    // 绕过 Vite 代理，直接指向 Django 后端
    const BACKEND_URL = 'http://localhost:8000';
    const form = document.createElement('form');
    form.method = 'GET';
    form.action = `${BACKEND_URL}/api/business/reports/export_bills/`;
    form.style.display = 'none';
    
    const fields: Record<string, string> = { token: token || '' };
    if (filters.status) fields.status = filters.status;
    if (filters.bill_type) fields.bill_type = filters.bill_type;
    
    for (const [key, value] of Object.entries(fields)) {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = key;
        input.value = value;
        form.appendChild(input);
    }
    
    document.body.appendChild(form);
    form.submit();
    document.body.removeChild(form);
    
    ElMessage.success('已触发数据导出');
}

onMounted(() => {
  fetchData()
  ElMessage.success('系统已更新: v2.1 (下载修复版)')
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

.text-danger {
    color: #ef4444;
    font-weight: 600;
}
.text-secondary {
    color: var(--text-secondary);
}
.flex { display: flex; align-items: center; }
.gap-2 { gap: 8px; }

.pagination-container {
    padding: 16px;
    display: flex;
    justify-content: flex-end;
}
.mr-1 { margin-right: 4px; }
.demo-tabs {
    margin: 0 20px;
}
.el-dropdown-link {
    cursor: pointer;
    color: var(--el-color-primary);
    display: flex;
    align-items: center;
    font-size: 13px;
    margin-left: 8px;
}
.action-buttons {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 8px;
}
.text-success { color: #67C23A; }

.payment-info {
    padding: 0 20px 20px;
}
.payment-info .info-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 12px;
    font-size: 14px;
}
.payment-info .label {
    color: var(--text-secondary);
}
.payment-info .value {
    font-weight: 500;
}
</style>
