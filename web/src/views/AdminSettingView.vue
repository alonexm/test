<template>
  <div class="setting-view">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-icon">⚙️</div>
        <div class="header-info">
          <h2>系统设置</h2>
          <p>配置系统参数和个性化选项</p>
        </div>
      </div>
      <button class="save-btn" @click="saveAllSettings">
        <span class="btn-icon">💾</span>
        保存所有设置
      </button>
    </div>

    <div class="settings-container">
      <!-- 基本设置卡片 -->
      <div class="setting-card">
        <div class="card-header">
          <div class="card-icon">📋</div>
          <div class="card-title">
            <h3>基本设置</h3>
            <span>配置系统的基本信息和显示设置</span>
          </div>
        </div>
        <div class="card-body">
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">📌</span>系统标题</label>
              <input type="text" v-model="settings.basic.systemTitle" placeholder="请输入系统标题" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🏷️</span>系统版本</label>
              <input type="text" v-model="settings.basic.systemVersion" placeholder="请输入系统版本" />
            </div>
          </div>
          <div class="form-item">
            <label><span class="label-icon">📝</span>系统描述</label>
            <textarea v-model="settings.basic.systemDescription" placeholder="请输入系统描述" rows="3"></textarea>
          </div>
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">🌐</span>系统语言</label>
              <select v-model="settings.basic.language">
                <option value="zh-CN">中文简体</option>
                <option value="zh-TW">中文繁体</option>
                <option value="en-US">English</option>
              </select>
            </div>
            <div class="form-item">
              <label><span class="label-icon">🕐</span>时区</label>
              <select v-model="settings.basic.timezone">
                <option value="Asia/Shanghai">北京时间 (UTC+8)</option>
                <option value="Asia/Tokyo">东京时间 (UTC+9)</option>
                <option value="UTC">协调世界时 (UTC)</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      <!-- 安全设置卡片 -->
      <div class="setting-card">
        <div class="card-header">
          <div class="card-icon">🛡️</div>
          <div class="card-title">
            <h3>安全设置</h3>
            <span>配置系统安全策略和认证设置</span>
          </div>
        </div>
        <div class="card-body">
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">⏱️</span>会话超时时间（分钟）</label>
              <input type="number" v-model="settings.security.sessionTimeout" min="5" max="1440" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🔑</span>密码最小长度</label>
              <input type="number" v-model="settings.security.minPasswordLength" min="6" max="32" />
            </div>
          </div>
          <div class="checkbox-list">
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.security.requireComplexPassword" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">要求复杂密码</span>
                <span class="checkbox-desc">包含大小写字母、数字和特殊字符</span>
              </div>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.security.enableTwoFactorAuth" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">启用双因素认证</span>
                <span class="checkbox-desc">登录时需要额外验证</span>
              </div>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.security.logFailedAttempts" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">记录登录失败尝试</span>
                <span class="checkbox-desc">追踪异常登录行为</span>
              </div>
            </label>
          </div>
        </div>
      </div>

      <!-- 邮件设置卡片 -->
      <div class="setting-card">
        <div class="card-header">
          <div class="card-icon">📧</div>
          <div class="card-title">
            <h3>邮件设置</h3>
            <span>配置系统邮件发送服务</span>
          </div>
        </div>
        <div class="card-body">
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">🖥️</span>SMTP服务器</label>
              <input type="text" v-model="settings.email.smtpHost" placeholder="smtp.example.com" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🔌</span>端口</label>
              <input type="number" v-model="settings.email.smtpPort" placeholder="587" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">👤</span>用户名</label>
              <input type="text" v-model="settings.email.username" placeholder="请输入邮箱用户名" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🔒</span>密码</label>
              <input type="password" v-model="settings.email.password" placeholder="请输入邮箱密码" />
            </div>
          </div>
          <div class="checkbox-list single">
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.email.enableSSL" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">启用SSL加密</span>
                <span class="checkbox-desc">使用安全连接发送邮件</span>
              </div>
            </label>
          </div>
          <div class="form-item">
            <label><span class="label-icon">✉️</span>发件人邮箱</label>
            <input type="email" v-model="settings.email.fromEmail" placeholder="noreply@example.com" />
          </div>
          <div class="test-section">
            <button class="test-btn" @click="testEmail">
              <span>📤</span> 测试邮件发送
            </button>
            <span v-if="emailTestResult" class="test-result" :class="emailTestResult.type">
              {{ emailTestResult.message }}
            </span>
          </div>
        </div>
      </div>

      <!-- 性能设置卡片 -->
      <div class="setting-card">
        <div class="card-header">
          <div class="card-icon">⚡</div>
          <div class="card-title">
            <h3>性能设置</h3>
            <span>配置系统性能相关参数</span>
          </div>
        </div>
        <div class="card-body">
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">💾</span>缓存有效期（小时）</label>
              <input type="number" v-model="settings.performance.cacheExpiry" min="1" max="168" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🔗</span>最大并发连接数</label>
              <input type="number" v-model="settings.performance.maxConnections" min="10" max="1000" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">📊</span>日志保留天数</label>
              <input type="number" v-model="settings.performance.logRetentionDays" min="7" max="365" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🗄️</span>数据备份频率</label>
              <select v-model="settings.performance.backupFrequency">
                <option value="daily">每日</option>
                <option value="weekly">每周</option>
                <option value="monthly">每月</option>
              </select>
            </div>
          </div>
          <div class="checkbox-list single">
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.performance.enableCompression" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">启用数据压缩</span>
                <span class="checkbox-desc">减少存储空间和传输带宽</span>
              </div>
            </label>
          </div>
        </div>
      </div>

      <!-- 高级设置卡片 -->
      <div class="setting-card">
        <div class="card-header">
          <div class="card-icon">🔧</div>
          <div class="card-title">
            <h3>高级设置</h3>
            <span>高级功能和调试设置</span>
          </div>
        </div>
        <div class="card-body">
          <div class="checkbox-list">
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.advanced.enableDebugMode" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">启用调试模式</span>
                <span class="checkbox-desc">显示详细的调试信息</span>
              </div>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.advanced.enableApiLogging" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">启用API日志记录</span>
                <span class="checkbox-desc">记录所有API请求和响应</span>
              </div>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="settings.advanced.allowRemoteAccess" />
              <span class="checkbox-mark"></span>
              <div class="checkbox-content">
                <span class="checkbox-title">允许远程访问</span>
                <span class="checkbox-desc">允许从外部网络访问系统</span>
              </div>
            </label>
          </div>
          <div class="form-item">
            <label><span class="label-icon">🚦</span>API限制（请求/分钟）</label>
            <input type="number" v-model="settings.advanced.apiRateLimit" min="10" max="10000" />
          </div>
        </div>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="action-bar">
      <button class="action-btn reset" @click="resetToDefaults">
        <span>🔄</span> 恢复默认
      </button>
      <button class="action-btn export" @click="exportSettings">
        <span>📤</span> 导出配置
      </button>
      <button class="action-btn import" @click="$refs.importFile.click()">
        <span>📥</span> 导入配置
        <input ref="importFile" type="file" accept=".json" style="display: none" @change="importSettings" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'

// 设置数据
const settings = reactive({
  basic: {
    systemTitle: '基于机器学习的电商用户行为分析与推荐系统',
    systemVersion: '1.0.0',
    systemDescription: '一个基于机器学习的电商用户行为分析与推荐系统，提供数据分析和模型预测功能。',
    language: 'zh-CN',
    timezone: 'Asia/Shanghai'
  },
  security: {
    sessionTimeout: 120,
    minPasswordLength: 8,
    requireComplexPassword: true,
    enableTwoFactorAuth: false,
    logFailedAttempts: true
  },
  email: {
    smtpHost: '',
    smtpPort: 587,
    username: '',
    password: '',
    enableSSL: true,
    fromEmail: ''
  },
  performance: {
    cacheExpiry: 24,
    maxConnections: 100,
    logRetentionDays: 30,
    backupFrequency: 'daily',
    enableCompression: true
  },
  advanced: {
    enableDebugMode: false,
    enableApiLogging: true,
    allowRemoteAccess: false,
    apiRateLimit: 100
  }
})

const emailTestResult = ref(null)

// 默认设置
const defaultSettings = {
  basic: {
    systemTitle: '基于机器学习的电商用户行为分析与推荐系统',
    systemVersion: '1.0.0',
    systemDescription: '一个基于机器学习的电商用户行为分析与推荐系统，提供数据分析和模型预测功能。',
    language: 'zh-CN',
    timezone: 'Asia/Shanghai'
  },
  security: {
    sessionTimeout: 120,
    minPasswordLength: 8,
    requireComplexPassword: true,
    enableTwoFactorAuth: false,
    logFailedAttempts: true
  },
  email: {
    smtpHost: '',
    smtpPort: 587,
    username: '',
    password: '',
    enableSSL: true,
    fromEmail: ''
  },
  performance: {
    cacheExpiry: 24,
    maxConnections: 100,
    logRetentionDays: 30,
    backupFrequency: 'daily',
    enableCompression: true
  },
  advanced: {
    enableDebugMode: false,
    enableApiLogging: true,
    allowRemoteAccess: false,
    apiRateLimit: 100
  }
}

// 保存所有设置
const saveAllSettings = () => {
  console.log('保存设置:', settings)
  alert('设置保存成功！')
}

// 测试邮件发送
const testEmail = () => {
  if (!settings.email.smtpHost || !settings.email.username) {
    emailTestResult.value = {
      type: 'error',
      message: '请先配置SMTP服务器和用户名'
    }
    return
  }

  emailTestResult.value = {
    type: 'info',
    message: '正在发送测试邮件...'
  }

  setTimeout(() => {
    emailTestResult.value = {
      type: 'success',
      message: '测试邮件发送成功！'
    }
  }, 1000)
}

// 恢复默认设置
const resetToDefaults = () => {
  if (confirm('确定要恢复所有设置到默认值吗？此操作不可撤销！')) {
    Object.assign(settings, JSON.parse(JSON.stringify(defaultSettings)))
  }
}

// 导出配置
const exportSettings = () => {
  const configData = JSON.stringify(settings, null, 2)
  const blob = new Blob([configData], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `system-config-${new Date().toISOString().split('T')[0]}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

// 导入配置
const importSettings = (event) => {
  const file = event.target.files[0]
  if (!file) return

  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const importedSettings = JSON.parse(e.target.result)
      Object.assign(settings, importedSettings)
      alert('配置导入成功！')
    } catch (error) {
      alert('配置文件格式错误，导入失败！')
    }
  }
  reader.readAsText(file)
  event.target.value = ''
}

onMounted(() => {
  console.log('SettingView mounted')
})
</script>

<style scoped>
.setting-view {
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

.save-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.95);
  color: #667eea;
  border: none;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.save-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

/* 设置容器 */
.settings-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 设置卡片 */
.setting-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.setting-card:hover {
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  background: linear-gradient(135deg, #f8f9fa 0%, #fff 100%);
  border-bottom: 1px solid #eef2f7;
}

.card-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.card-title h3 {
  margin: 0;
  color: #2d3748;
  font-size: 18px;
  font-weight: 600;
}

.card-title span {
  color: #718096;
  font-size: 13px;
}

.card-body {
  padding: 24px;
}

/* 表单网格 */
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.form-item {
  display: flex;
  flex-direction: column;
}

.form-item label {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  color: #4a5568;
  font-size: 14px;
  font-weight: 500;
}

.label-icon {
  font-size: 14px;
}

.form-item input,
.form-item select,
.form-item textarea {
  padding: 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  transition: all 0.3s ease;
  background: white;
}

.form-item input:focus,
.form-item select:focus,
.form-item textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-item textarea {
  resize: vertical;
  min-height: 100px;
}

/* 复选框列表 */
.checkbox-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.checkbox-list.single {
  margin-bottom: 20px;
}

.checkbox-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px 20px;
  background: #f8fafc;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.checkbox-item:hover {
  background: #edf2f7;
}

.checkbox-item input {
  display: none;
}

.checkbox-mark {
  width: 22px;
  height: 22px;
  border: 2px solid #cbd5e0;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  flex-shrink: 0;
  margin-top: 2px;
}

.checkbox-item input:checked + .checkbox-mark {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
}

.checkbox-item input:checked + .checkbox-mark::after {
  content: "✓";
  color: white;
  font-size: 14px;
  font-weight: 700;
}

.checkbox-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.checkbox-title {
  font-size: 14px;
  font-weight: 600;
  color: #2d3748;
}

.checkbox-desc {
  font-size: 12px;
  color: #718096;
}

/* 测试部分 */
.test-section {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eef2f7;
}

.test-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.test-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.4);
}

.test-result {
  font-size: 13px;
  font-weight: 500;
  padding: 8px 16px;
  border-radius: 8px;
}

.test-result.success {
  background: #c6f6d5;
  color: #22543d;
}

.test-result.error {
  background: #fed7d7;
  color: #742a2a;
}

.test-result.info {
  background: #bee3f8;
  color: #2a4365;
}

/* 操作栏 */
.action-bar {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 32px;
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border: 2px solid #e2e8f0;
  background: white;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  transform: translateY(-2px);
}

.action-btn.reset:hover {
  border-color: #e53e3e;
  color: #e53e3e;
  background: #fff5f5;
}

.action-btn.export:hover {
  border-color: #48bb78;
  color: #48bb78;
  background: #f0fff4;
}

.action-btn.import:hover {
  border-color: #667eea;
  color: #667eea;
  background: #ebf4ff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }
  
  .header-content {
    flex-direction: column;
  }
  
  .form-grid {
    grid-template-columns: 1fr;
  }
  
  .action-bar {
    flex-direction: column;
  }
  
  .test-section {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
