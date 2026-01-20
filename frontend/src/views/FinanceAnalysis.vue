<template>
  <div class="page-container">
    <div class="analysis-header">
         <h2>财务分析中心</h2>
         <p class="text-secondary">实时掌握项目经营状况与未来收支预测</p>
    </div>
    
    <div class="filter-card">
        <div class="filter-left">
            <el-select v-model="filters.project_id" placeholder="选择项目" clearable filterable style="width: 220px; margin-right: 12px" @change="handleProjectChange" id="analysis_project" name="analysis_project">
                <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
            </el-select>

             <el-select v-model="filters.customer_id" placeholder="选择客户" clearable filterable style="width: 220px; margin-right: 12px" id="analysis_customer" name="analysis_customer">
                <el-option v-for="c in filteredCustomers" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
            
            <el-radio-group v-if="activeTab === 'analysis'" v-model="filters.mode" style="margin-right: 12px">
                <el-radio-button value="range">日期范围</el-radio-button>
                <el-radio-button value="quarter">按季度</el-radio-button>
                <el-radio-button value="year">按年份</el-radio-button>
            </el-radio-group>
            
            <div v-if="activeTab === 'analysis'" style="display: flex; align-items: center; margin-right: 12px">
                <el-date-picker
                    v-if="filters.mode === 'range'"
                    v-model="filters.dateRange"
                    type="daterange"
                    range-separator="至"
                    start-placeholder="开始日期"
                    end-placeholder="结束日期"
                    value-format="YYYY-MM-DD"
                    style="width: 240px"
                    :id="['analysis_date_range_start', 'analysis_date_range_end']"
                    :name="['date_range_start', 'date_range_end']"
                />
                
                <el-date-picker
                    v-if="filters.mode === 'year' || filters.mode === 'quarter'"
                    v-model="filters.year"
                    type="year"
                    placeholder="选择年份"
                    value-format="YYYY"
                    style="width: 120px; margin-right: 8px"
                    id="analysis_year"
                    name="analysis_year"
                />
                
                <el-radio-group v-if="filters.mode === 'quarter'" v-model="filters.quarter">
                    <el-radio-button :value="1">Q1</el-radio-button>
                    <el-radio-button :value="2">Q2</el-radio-button>
                    <el-radio-button :value="3">Q3</el-radio-button>
                    <el-radio-button :value="4">Q4</el-radio-button>
                </el-radio-group>
            </div>
            
            <el-select 
                v-if="activeTab === 'forecast'" 
                v-model="filters.months" 
                placeholder="预测周期" 
                style="width: 150px; margin-right: 12px"
                id="analysis_forecast_months"
                name="analysis_forecast_months"
            >
                <el-option label="未来半年" :value="6" />
                <el-option label="未来一年" :value="12" />
            </el-select>
        </div>
        
        <div class="filter-right">
            <el-button type="primary" icon="Search" :loading="loading" @click="fetchData">开始分析</el-button>
            <el-button icon="Download" @click="exportData">导出报表</el-button>
        </div>
    </div>
    
    <el-card class="content-card" shadow="never" v-loading="loading">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="analysis-tabs">
            <el-tab-pane label="历史营收分析" name="analysis">
                <div class="chart-container">
                    <el-row :gutter="24">
                        <el-col :span="8">
                            <div class="stat-box primary-bg">
                                <div class="label">总实际收入</div>
                                <div class="value">¥ {{ formatMoney(stats.total_income) }}</div>
                                <div class="trend">
                                    <span class="up"><el-icon><Top /></el-icon> 12.5%</span> 同比增长
                                </div>
                            </div>
                        </el-col>
                        <el-col :span="8">
                            <div class="stat-box blue-bg">
                                <div class="label">租金收入</div>
                                <div class="value">¥ {{ formatMoney(stats.rent_total) }}</div>
                            </div>
                        </el-col>
                        <el-col :span="8">
                            <div class="stat-box green-bg">
                                <div class="label">物业费收入</div>
                                <div class="value">¥ {{ formatMoney(stats.property_total) }}</div>
                            </div>
                        </el-col>
                    </el-row>
                    
                    <!-- Chart Container -->
                    <div class="visual-chart-placeholder" ref="chartRef" style="background: #fff; border: 1px solid #eee;">
                    </div>
                </div>
            </el-tab-pane>
            
            <el-tab-pane label="未来营收预测" name="forecast">
                <el-alert 
                    title="预测逻辑说明" 
                    type="info" 
                    description="基于当前活跃合同的月租金 * 剩余月数估算，不包含临时性费用或违约金。" 
                    show-icon 
                    :closable="false" 
                    style="margin-bottom: 24px"
                    class="custom-alert"
                />
                 <el-row :gutter="24">
                    <el-col :span="8">
                        <el-card shadow="hover" class="forecast-card">
                            <template #header>预计总收入</template>
                            <div class="forecast-value">¥ {{ formatMoney(forecast.total_forecast) }}</div>
                        </el-card>
                    </el-col>
                    <el-col :span="8">
                         <el-card shadow="hover" class="forecast-card">
                            <template #header>预计租金</template>
                            <div class="forecast-value text-blue">¥ {{ formatMoney(forecast.forecast_rent) }}</div>
                        </el-card>
                    </el-col>
                    <el-col :span="8">
                         <el-card shadow="hover" class="forecast-card">
                            <template #header>预计物业费</template>
                            <div class="forecast-value text-green">¥ {{ formatMoney(forecast.forecast_property) }}</div>
                        </el-card>
                    </el-col>
                </el-row>
                
                 <div class="visual-chart-placeholder" style="margin-top: 24px">
                    <p>此处展示未来现金流预测柱状图</p>
                </div>
            </el-tab-pane>
        </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, watch, nextTick } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const customers = ref<any[]>([])
const projects = ref<any[]>([])
const activeTab = ref('analysis')
const chartRef = ref<HTMLElement | null>(null)
const loading = ref(false)
let myChart: echarts.ECharts | null = null

// Filter Modes: 'range', 'quarter', 'year'
type FilterMode = 'range' | 'quarter' | 'year'

const filters = reactive({
    project_id: null,
    customer_id: null,
    mode: 'range' as FilterMode,
    dateRange: [] as string[],
    year: new Date().getFullYear(),
    quarter: 1, // 1-4
    months: 6
})

const stats = reactive({
    total_income: 0,
    rent_total: 0,
    property_total: 0,
    trend: { dates: [], rent: [], property: [] }
})

const forecast = reactive({
    total_forecast: 0,
    forecast_rent: 0,
    forecast_property: 0
})

const formatMoney = (val: number) => {
    if (isNaN(val)) return '0.00'
    return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const fetchDependencies = async () => {
    try {
        const pRes: any = await request.get('/settings/projects/')
        projects.value = Array.isArray(pRes) ? pRes : pRes.results
        
        const cRes: any = await request.get('/business/customers/')
        customers.value = Array.isArray(cRes) ? cRes : cRes.results
    } catch (e) {
        console.error(e) 
    }
}

const filteredCustomers = computed(() => {
    if (!filters.project_id) return customers.value
    return customers.value.filter((c: any) => c.project === filters.project_id)
})

const handleProjectChange = () => {
    filters.customer_id = null
    fetchData()
}

// Compute effective date range based on mode
const effectiveDateRange = computed(() => {
    if (filters.mode === 'range') {
        return filters.dateRange && filters.dateRange.length === 2 ? filters.dateRange : [null, null]
    } else if (filters.mode === 'year') {
        return [`${filters.year}-01-01`, `${filters.year}-12-31`]
    } else if (filters.mode === 'quarter') {
        const y = filters.year
        const q = filters.quarter
        let start = '', end = ''
        if (q === 1) { start = `${y}-01-01`; end = `${y}-03-31`; }
        else if (q === 2) { start = `${y}-04-01`; end = `${y}-06-30`; }
        else if (q === 3) { start = `${y}-07-01`; end = `${y}-09-30`; }
        else { start = `${y}-10-01`; end = `${y}-12-31`; }
        return [start, end]
    }
    return [null, null]
})

const initChart = () => {
    if (!chartRef.value) return
    if (myChart) myChart.dispose()
    
    myChart = echarts.init(chartRef.value)
    
    // Check if data is empty
    if (!stats.trend.dates || stats.trend.dates.length === 0) {
        myChart.setOption({
            title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#999' } },
            grid: { containLabel: true }
        })
        return
    }
    
    const option = {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        legend: {
            data: ['租金收入', '物业费'],
            bottom: 0
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '10%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: stats.trend.dates || []
        },
        yAxis: {
            type: 'value'
        },
        series: [
            {
                name: '租金收入',
                type: 'bar',
                stack: 'total',
                emphasis: { focus: 'series' },
                data: stats.trend.rent || [],
                itemStyle: { color: '#4f46e5' }
            },
            {
                name: '物业费',
                type: 'bar',
                stack: 'total',
                emphasis: { focus: 'series' },
                data: stats.trend.property || [],
                itemStyle: { color: '#16a34a' }
            }
        ]
    }
    
    myChart.setOption(option)
}

const fetchData = async () => {
    loading.value = true
    if (activeTab.value === 'analysis') {
        try {
            const params: any = {}
            if (filters.project_id) params.project_id = filters.project_id
            if (filters.customer_id) params.customer_id = filters.customer_id
            
            const [start, end] = effectiveDateRange.value
            if (start && end) {
                params.start_date = start
                params.end_date = end
            }
            
            const res: any = await request.get('/business/reports/analysis/', { params })
            // Safe assignment
            stats.total_income = res.total_income
            stats.rent_total = res.rent_total
            stats.property_total = res.property_total
            if (res.trend) {
                stats.trend = res.trend
            } else {
                stats.trend = { dates:[], rent:[], property:[] }
            }
            
            nextTick(() => {
                initChart()
            })
            ElMessage.success('分析数据已更新')
            
        } catch (e) {
             console.error(e)
             ElMessage.error('获取分析数据失败')
        } finally {
            loading.value = false
        }
    } else {
        try {
             const params: any = { months: filters.months }
             if (filters.project_id) params.project_id = filters.project_id
             if (filters.customer_id) params.customer_id = filters.customer_id
             
             const res: any = await request.get('/business/reports/forecast/', { params })
             Object.assign(forecast, res)
             ElMessage.success('预测数据已更新')
        } catch (e) {
            console.error(e)
            ElMessage.error('获取预测数据失败')
        } finally {
            loading.value = false
        }
    }
}

const handleTabChange = () => {
    fetchData()
}

const exportData = () => {
    const baseUrl = 'http://127.0.0.1:8000/api/business/reports'
    let url = ''
    const params = new URLSearchParams()
    
    if (activeTab.value === 'analysis') {
        url = `${baseUrl}/export_analysis/`
        
        if (filters.project_id) params.append('project_id', filters.project_id)
        if (filters.customer_id) params.append('customer_id', filters.customer_id)
        
        const [start, end] = effectiveDateRange.value
        if (start && end) {
            params.append('start_date', start)
            params.append('end_date', end)
        }
    } else {
        url = `${baseUrl}/export_forecast/`
        params.append('months', filters.months.toString())
        if (filters.project_id) params.append('project_id', filters.project_id)
        if (filters.customer_id) params.append('customer_id', filters.customer_id)
    }
    
    window.open(`${url}?${params.toString()}`, '_blank')
}

// Watch filters that affect data
watch(() => [filters.mode, filters.year, filters.quarter], () => {
    if (activeTab.value === 'analysis') fetchData()
})

onMounted(() => {
    fetchDependencies()
    fetchData() // Initial load
    window.addEventListener('resize', () => {
        myChart?.resize()
    })
})
</script>

<style scoped>
.analysis-header {
    margin-bottom: 24px;
}
.analysis-header h2 { margin: 0 0 8px 0; font-size: 24px; color: var(--text-main); }
.text-secondary { color: var(--text-secondary); margin: 0; font-size: 14px; }

.filter-card {
    background: #fff;
    padding: 20px 24px;
    border-radius: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    box-shadow: var(--shadow-sm);
}

.filter-left, .filter-right {
    display: flex;
    align-items: center;
}

.content-card {
    border-radius: 12px;
    min-height: 500px;
}

.stat-box {
    background: #f8fafc;
    border-radius: 12px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    height: 120px;
}

.stat-box.primary-bg { background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%); color: white; }
.stat-box.primary-bg .label { color: rgba(255,255,255,0.8); }
.stat-box.primary-bg .value { color: white; }
.stat-box.primary-bg .trend { color: rgba(255,255,255,0.9); }

.stat-box.blue-bg { background: #eff6ff; border: 1px solid #dbeafe; }
.stat-box.blue-bg .value { color: #2563eb; }

.stat-box.green-bg { background: #f0fdf4; border: 1px solid #dcfce7; }
.stat-box.green-bg .value { color: #16a34a; }

.label {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: 8px;
}

.value {
    font-size: 30px;
    font-weight: 700;
    font-family: 'DIN Alternate', sans-serif;
    color: var(--text-main);
}

.trend {
    margin-top: 8px;
    font-size: 13px;
    display: flex;
    align-items: center;
    gap: 4px;
}

.visual-chart-placeholder {
    height: 300px;
    background: #f9fafb;
    border: 2px dashed #e5e7eb;
    border-radius: 12px;
    margin-top: 32px;
    padding: 12px;
}

.forecast-card .forecast-value {
    font-size: 24px;
    font-weight: 700;
    color: var(--text-main);
}
.text-blue { color: #2563eb !important; }
.text-green { color: #16a34a !important; }

.custom-alert {
    background-color: #f0f9ff;
    border: 1px solid #bae6fd;
}
</style>
