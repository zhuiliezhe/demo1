<template>
  <div class="page-container">
    <div class="dashboard-header">
         <h2>工作台</h2>
         <p class="text-secondary">欢迎回来，这里是您的各项业务概览</p>
    </div>

    <el-row :gutter="24">
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
              <div class="stat-info">
                  <div class="stat-label">在租客户数</div>
                  <div class="stat-value" v-loading="loading">{{ stats.customer_count }}</div>
              </div>
              <div class="stat-icon icon-blue">
                  <el-icon><User /></el-icon>
              </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
              <div class="stat-info">
                  <div class="stat-label">待收租金</div>
                  <div class="stat-value" v-loading="loading">¥ {{ formatMoney(stats.pending_rent) }}</div>
              </div>
              <div class="stat-icon icon-green">
                  <el-icon><Money /></el-icon>
              </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
              <div class="stat-info">
                  <div class="stat-label">逾期账单数</div>
                  <div class="stat-value text-red" v-loading="loading">{{ stats.overdue_count }}</div>
              </div>
              <div class="stat-icon icon-red">
                  <el-icon><Warning /></el-icon>
              </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- Placeholder for visual chart or recent activity -->
    <el-row :gutter="24" style="margin-top: 24px;">
        <el-col :span="16">
            <el-card class="chart-card" header="快捷入口">
                <div class="quick-actions">
                    <el-button type="primary" plain icon="Plus">新增客户</el-button>
                    <el-button type="success" plain icon="DocumentAdd">创建账单</el-button>
                    <el-button type="warning" plain icon="DataLine">查看报表</el-button>
                </div>
            </el-card>
        </el-col>
        <el-col :span="8">
            <el-card class="notice-card" header="系统公告">
                <div class="notice-list">
                    <div class="notice-item">
                        <span class="dot"></span>
                        <span class="text">系统将于本周六进行例行维护</span>
                    </div>
                     <div class="notice-item">
                        <span class="dot"></span>
                        <span class="text">新的财务报表功能已上线</span>
                    </div>
                </div>
            </el-card>
        </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import request from '../utils/request'

const loading = ref(false)
const stats = reactive({
    customer_count: 0,
    pending_rent: 0,
    overdue_count: 0
})

const formatMoney = (val: number) => {
    return val.toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const fetchStats = async () => {
    loading.value = true
    try {
        const res: any = await request.get('/business/reports/dashboard_stats/')
        stats.customer_count = res.customer_count || 0
        stats.pending_rent = res.pending_rent || 0
        stats.overdue_count = res.overdue_count || 0
    } catch (e) {
        console.error(e)
    } finally {
        loading.value = false
    }
}

onMounted(() => {
    fetchStats()
})
</script>

<style scoped>
.dashboard-header {
    margin-bottom: 24px;
}
.dashboard-header h2 {
    margin: 0 0 8px 0;
    font-size: 24px;
    color: var(--text-main);
}
.text-secondary {
    color: var(--text-secondary);
    margin: 0;
    font-size: 14px;
}

.stat-card {
    height: 140px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.stat-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 10px;
}

.stat-label {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: 8px;
}

.stat-value {
    font-size: 28px;
    font-weight: 700;
    color: var(--text-main);
    font-family: 'DIN Alternate', 'Helvetica Neue', sans-serif; /* Example number font */
}

.text-red { color: #eb4d4b; }

.stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
}

.icon-blue { background: #e0e7ff; color: var(--primary-color); }
.icon-green { background: #dcfce7; color: #16a34a; }
.icon-red { background: #fee2e2; color: #dc2626; }

.quick-actions {
    display: flex;
    gap: 16px;
    padding: 10px 0;
}

.notice-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.notice-item {
    display: flex;
    align-items: center;
    font-size: 14px;
    color: var(--text-secondary);
}

.dot {
    width: 6px;
    height: 6px;
    background: var(--primary-color);
    border-radius: 50%;
    margin-right: 10px;
}
</style>
