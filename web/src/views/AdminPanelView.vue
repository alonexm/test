<template>
  <div class="panel-view">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-icon">📊</div>
        <div class="header-info">
          <h2>管理面板</h2>
          <p>数据驱动决策，实时监控系统状态</p>
        </div>
      </div>
      <div class="header-actions">
        <div class="system-badge">
          <span class="badge-dot"></span>
          <span>系统正常</span>
        </div>
        <button class="refresh-btn" @click="refreshData">
          <span class="btn-icon">🔄</span>
          刷新数据
        </button>
      </div>
    </div>

    <!-- 统计卡片区域 -->
    <div class="stats-section">
      <div class="stat-card users-card">
        <div class="stat-icon">👥</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalUsers }}</div>
          <div class="stat-label">用户总数</div>
          <div class="stat-trend positive">
            <span>↑</span> +12% 本月
          </div>
        </div>
      </div>
      <div class="stat-card visits-card">
        <div class="stat-icon">📈</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.todayVisits }}</div>
          <div class="stat-label">今日访问</div>
          <div class="stat-trend positive">
            <span>↑</span> +8% 昨日
          </div>
        </div>
      </div>
      <div class="stat-card accuracy-card">
        <div class="stat-icon">🎯</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.accuracy }}%</div>
          <div class="stat-label">准确率</div>
          <div class="stat-trend positive">
            <span>↑</span> +2% 提升
          </div>
        </div>
      </div>
      <div class="stat-card status-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.systemStatus }}</div>
          <div class="stat-label">系统状态</div>
          <div class="stat-metrics">
            <span>CPU: 42%</span>
            <span>内存: 68%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-section">
      <!-- 图表区域 -->
      <div class="charts-grid">
        <div class="chart-card primary-chart">
          <div class="card-header">
            <div class="header-left">
              <span class="card-icon">📊</span>
              <h3>用户活跃度趋势</h3>
            </div>
            <div class="time-filters">
              <button class="filter-btn active">7天</button>
              <button class="filter-btn">30天</button>
              <button class="filter-btn">90天</button>
            </div>
          </div>
          <div class="card-body">
            <div class="chart-area">
              <div class="chart-placeholder">
                <div class="placeholder-icon">📈</div>
                <div class="placeholder-text">图表区域</div>
                <div class="placeholder-hint">可集成ECharts等图表库展示趋势数据</div>
              </div>
            </div>
          </div>
        </div>

        <div class="chart-card secondary-chart">
          <div class="card-header">
            <div class="header-left">
              <span class="card-icon">🎯</span>
              <h3>性能指标</h3>
            </div>
            <div class="time-filters">
              <button class="filter-btn active">实时</button>
              <button class="filter-btn">历史</button>
            </div>
          </div>
          <div class="card-body">
            <div class="chart-area">
              <div class="chart-placeholder">
                <div class="placeholder-icon">📊</div>
                <div class="placeholder-text">性能监控</div>
                <div class="placeholder-hint">模型性能、召回率等指标</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 活动记录区域 -->
      <div class="activity-card">
        <div class="card-header">
          <div class="header-left">
            <span class="card-icon">🕒</span>
            <h3>活动记录</h3>
          </div>
          <div class="header-right">
            <span class="record-count">{{ recentActivities.length }} 条记录</span>
            <span class="last-update">刚刚更新</span>
          </div>
        </div>
        <div class="card-body">
          <div class="activity-filters">
            <button class="activity-filter active">全部</button>
            <button class="activity-filter">分析</button>
            <button class="activity-filter">系统</button>
            <button class="activity-filter">用户</button>
          </div>
          
          <div class="activity-list">
            <div v-for="activity in recentActivities" :key="activity.id" class="activity-item">
              <div class="activity-dot" :class="activity.type"></div>
              <div class="activity-content">
                <div class="activity-header">
                  <span class="activity-time">{{ activity.time }}</span>
                  <span class="activity-badge" :class="activity.type">
                    {{ activity.type === 'success' ? '✅' : activity.type === 'info' ? 'ℹ️' : '👤' }}
                    {{ activity.typeLabel }}
                  </span>
                </div>
                <div class="activity-message">{{ activity.content }}</div>
                <div class="activity-actions">
                  <button class="action-btn primary">查看详情</button>
                  <button class="action-btn">标记已读</button>
                </div>
              </div>
            </div>
          </div>

          <div class="load-more">
            <button class="load-more-btn">
              <span>⬇️</span> 加载更多
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const stats = ref({
  totalUsers: 1247,
  todayVisits: 89,
  accuracy: 94.2,
  systemStatus: '正常'
})

const recentActivities = ref([
  {
    id: 1,
    time: '10:30',
    content: '用户数据分析任务完成，处理了 1,234 条记录',
    type: 'success',
    typeLabel: '分析'
  },
  {
    id: 2,
    time: '09:15',
    content: '模型预测服务启动成功，当前版本 v2.1.0',
    type: 'info',
    typeLabel: '系统'
  },
  {
    id: 3,
    time: '08:45',
    content: '新用户注册：张三 (zhangsan@example.com)',
    type: 'user',
    typeLabel: '用户'
  },
  {
    id: 4,
    time: '08:00',
    content: '系统自动备份完成，备份大小 2.3GB',
    type: 'info',
    typeLabel: '系统'
  }
])

const refreshData = () => {
  console.log('刷新数据中...')
}

onMounted(() => {
  console.log('PanelView mounted')
})
</script>

<style scoped>
.panel-view {
  padding: 0;
  min-height: 100%;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8eb 100%);
}

/* 页面头部 */
.page-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 28px 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-radius: 16px;
  margin-bottom: 24px;
  box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
}

.header-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-icon {
  width: 56px;
  height: 56px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.header-info h2 {
  margin: 0;
  color: white;
  font-size: 24px;
  font-weight: 700;
}

.header-info p {
  margin: 4px 0 0;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.system-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: rgba(72, 187, 120, 0.9);
  color: white;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
}

.badge-dot {
  width: 8px;
  height: 8px;
  background: white;
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.95);
  color: #667eea;
  border: none;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.refresh-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

/* 统计卡片区域 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: flex-start;
  gap: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.users-card .stat-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.visits-card .stat-icon {
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
}

.accuracy-card .stat-icon {
  background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
}

.status-card .stat-icon {
  background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #718096;
  margin: 4px 0 8px;
}

.stat-trend {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 8px;
  border-radius: 6px;
}

.stat-trend.positive {
  background: #c6f6d5;
  color: #22543d;
}

.stat-trend.negative {
  background: #fed7d7;
  color: #742a2a;
}

.stat-metrics {
  display: flex;
  gap: 12px;
  font-size: 11px;
  color: #718096;
}

/* 主要内容区域 */
.main-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 图表网格 */
.charts-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
}

.chart-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.chart-card:hover {
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #eef2f7;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-icon {
  font-size: 20px;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #2d3748;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.record-count, .last-update {
  font-size: 13px;
  color: #718096;
}

.time-filters {
  display: flex;
  gap: 6px;
}

.filter-btn {
  padding: 6px 14px;
  background: #f7fafc;
  color: #4a5568;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.filter-btn:hover {
  background: #edf2f7;
}

.filter-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.card-body {
  padding: 24px;
}

/* 图表占位符 */
.chart-area {
  height: 280px;
}

.chart-placeholder {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f8fafc 0%, #edf2f7 100%);
  border: 2px dashed #e2e8f0;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.chart-placeholder:hover {
  border-color: #cbd5e0;
  background: #edf2f7;
}

.placeholder-icon {
  font-size: 48px;
  margin-bottom: 12px;
  opacity: 0.6;
}

.placeholder-text {
  font-size: 16px;
  font-weight: 600;
  color: #4a5568;
  margin-bottom: 4px;
}

.placeholder-hint {
  font-size: 13px;
  color: #718096;
}

/* 活动卡片 */
.activity-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.activity-filters {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.activity-filter {
  padding: 8px 16px;
  background: #f7fafc;
  color: #4a5568;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.activity-filter:hover {
  background: #edf2f7;
}

.activity-filter.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

/* 活动列表 */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.activity-item:hover {
  background: #edf2f7;
}

.activity-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-top: 4px;
  flex-shrink: 0;
}

.activity-dot.success {
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  box-shadow: 0 0 0 4px rgba(72, 187, 120, 0.2);
}

.activity-dot.info {
  background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
  box-shadow: 0 0 0 4px rgba(66, 153, 225, 0.2);
}

.activity-dot.user {
  background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
  box-shadow: 0 0 0 4px rgba(237, 137, 54, 0.2);
}

.activity-content {
  flex: 1;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.activity-time {
  font-size: 12px;
  color: #718096;
  background: #edf2f7;
  padding: 4px 10px;
  border-radius: 6px;
}

.activity-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
}

.activity-badge.success {
  background: linear-gradient(135deg, #c6f6d5 0%, #9ae6b4 100%);
  color: #22543d;
}

.activity-badge.info {
  background: linear-gradient(135deg, #bee3f8 0%, #90cdf4 100%);
  color: #2a4365;
}

.activity-badge.user {
  background: linear-gradient(135deg, #feebc8 0%, #fbd38d 100%);
  color: #744210;
}

.activity-message {
  font-size: 14px;
  color: #4a5568;
  line-height: 1.6;
  margin-bottom: 12px;
}

.activity-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 6px 14px;
  background: white;
  color: #4a5568;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: #f7fafc;
}

.action-btn.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.action-btn.primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* 加载更多 */
.load-more {
  margin-top: 20px;
  text-align: center;
}

.load-more-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 28px;
  background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
  color: #4a5568;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.load-more-btn:hover {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .stats-section {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }
  
  .header-content {
    flex-direction: column;
  }
  
  .header-actions {
    flex-direction: column;
    width: 100%;
  }
  
  .stats-section {
    grid-template-columns: 1fr;
  }
  
  .stat-card {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
  
  .card-header {
    flex-direction: column;
    gap: 12px;
  }
  
  .activity-filters {
    flex-wrap: wrap;
  }
  
  .activity-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
}
</style>
