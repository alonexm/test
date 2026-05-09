<template>
  <div class="center-view">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-icon">👤</div>
        <div class="header-info">
          <h2>个人中心</h2>
          <p>管理您的个人信息和账户设置</p>
        </div>
      </div>
      <button class="save-btn" @click="saveProfile">
        <span class="btn-icon">💾</span>
        保存资料
      </button>
    </div>

    <div class="center-container">
      <!-- 基本信息卡片 -->
      <div class="info-card profile-card">
        <div class="card-header">
          <div class="card-icon">📋</div>
          <div class="card-title">
            <h3>基本信息</h3>
            <span>管理您的个人基本信息和头像设置</span>
          </div>
        </div>
        <div class="card-body">
          <!-- 头像区域 -->
          <div class="avatar-area">
            <div class="avatar-wrapper">
              <img :src="profileData.avatar || '/public/favicon.ico'" :alt="profileData.username" class="avatar-img">
              <div class="avatar-badge">
                <span>{{ getRoleDisplay(profileData.role) }}</span>
              </div>
            </div>
            <div class="avatar-actions">
              <input type="file" id="avatar-upload" @change="handleAvatarChange" accept="image/*" style="display: none;">
              <label for="avatar-upload" class="btn-upload">
                <span>📷</span> 更换头像
              </label>
              <button class="btn-reset" @click="resetAvatar" type="button">
                <span>🔄</span> 重置
              </button>
            </div>
          </div>
          
          <!-- 表单区域 -->
          <div class="form-grid">
            <div class="form-item">
              <label><span class="label-icon">👤</span>用户名</label>
              <input type="text" v-model="profileData.username" disabled class="input-disabled" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">✏️</span>昵称</label>
              <input type="text" v-model="profileData.nickname" placeholder="请输入昵称" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">📧</span>邮箱</label>
              <input type="email" v-model="profileData.email" placeholder="请输入邮箱地址" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">📱</span>手机号</label>
              <input type="tel" v-model="profileData.phone" placeholder="请输入手机号" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🎭</span>角色</label>
              <input type="text" :value="getRoleDisplay(profileData.role)" disabled class="input-disabled" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">📅</span>注册时间</label>
              <input type="text" :value="formatDate(profileData.createdAt)" disabled class="input-disabled" />
            </div>
          </div>
          <div class="form-item full-width">
            <label><span class="label-icon">📝</span>个人简介</label>
            <textarea v-model="profileData.bio" placeholder="请输入个人简介" rows="3"></textarea>
          </div>
        </div>
      </div>

      <!-- 密码设置卡片 -->
      <div class="info-card password-card">
        <div class="card-header">
          <div class="card-icon">🔐</div>
          <div class="card-title">
            <h3>密码设置</h3>
            <span>修改您的登录密码，确保账户安全</span>
          </div>
        </div>
        <div class="card-body">
          <div class="form-grid">
            <div class="form-item full-width">
              <label><span class="label-icon">🔑</span>当前密码</label>
              <input type="password" v-model="passwordData.currentPassword" placeholder="请输入当前密码" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">🆕</span>新密码</label>
              <input type="password" v-model="passwordData.newPassword" placeholder="请输入新密码" />
            </div>
            <div class="form-item">
              <label><span class="label-icon">✅</span>确认密码</label>
              <input type="password" v-model="passwordData.confirmPassword" placeholder="请确认新密码" />
            </div>
          </div>
          <div class="card-actions">
            <button class="btn-primary" @click="updatePassword">
              <span>🔄</span> 更新密码
            </button>
          </div>
        </div>
      </div>

      <!-- 安全设置卡片 -->
      <div class="info-card security-card">
        <div class="card-header">
          <div class="card-icon">🛡️</div>
          <div class="card-title">
            <h3>安全设置</h3>
            <span>管理您的账户安全选项和登录记录</span>
          </div>
        </div>
        <div class="card-body">
          <div class="security-list">
            <div class="security-item">
              <div class="security-info">
                <div class="security-icon">🔐</div>
                <div class="security-text">
                  <h4>双因素认证</h4>
                  <p>为您的账户增加额外的安全保护</p>
                </div>
              </div>
              <label class="toggle-switch">
                <input type="checkbox" v-model="securityData.twoFactorEnabled">
                <span class="toggle-slider"></span>
              </label>
            </div>
            <div class="security-item">
              <div class="security-info">
                <div class="security-icon">📬</div>
                <div class="security-text">
                  <h4>登录邮件通知</h4>
                  <p>有新设备登录时发送邮件通知</p>
                </div>
              </div>
              <label class="toggle-switch">
                <input type="checkbox" v-model="securityData.loginNotificationEnabled">
                <span class="toggle-slider"></span>
              </label>
            </div>
            <div class="security-item">
              <div class="security-info">
                <div class="security-icon">⏰</div>
                <div class="security-text">
                  <h4>自动锁定</h4>
                  <p>长时间无操作时自动锁定账户</p>
                </div>
              </div>
              <label class="toggle-switch">
                <input type="checkbox" v-model="securityData.autoLockEnabled">
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
        </div>
      </div>

      <!-- 登录记录卡片 -->
      <div class="info-card records-card">
        <div class="card-header">
          <div class="card-icon">📊</div>
          <div class="card-title">
            <h3>最近登录</h3>
            <span>查看您的登录记录和设备信息</span>
          </div>
        </div>
        <div class="card-body">
          <div class="records-list">
            <div class="record-item" v-for="record in loginRecords" :key="record.id">
              <div class="record-icon" :class="record.status">
                {{ record.status === 'current' ? '🟢' : '⚪' }}
              </div>
              <div class="record-content">
                <div class="record-device">{{ record.device }}</div>
                <div class="record-location">{{ record.location }}</div>
              </div>
              <div class="record-meta">
                <div class="record-time">{{ formatDate(record.loginTime) }}</div>
                <div class="record-status" :class="record.status">
                  {{ record.status === 'current' ? '当前设备' : '历史登录' }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import http from '@/utils/http'

const userStore = useUserStore()

// 个人资料数据
const profileData = ref({
  username: '',
  nickname: '',
  email: '',
  phone: '',
  role: '',
  avatar: '',
  bio: '',
  createdAt: new Date()
})

// 密码数据
const passwordData = ref({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 安全设置数据
const securityData = ref({
  twoFactorEnabled: false,
  loginNotificationEnabled: true,
  autoLockEnabled: false
})

// 登录记录
const loginRecords = ref([
  {
    id: 1,
    device: 'Chrome 浏览器 (Windows)',
    location: '北京市, 中国',
    loginTime: new Date(),
    status: 'current'
  },
  {
    id: 2,
    device: 'Safari 浏览器 (macOS)',
    location: '上海市, 中国',
    loginTime: new Date(Date.now() - 24 * 60 * 60 * 1000),
    status: 'history'
  },
  {
    id: 3,
    device: 'Firefox 浏览器 (Linux)',
    location: '广州市, 中国',
    loginTime: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000),
    status: 'history'
  }
])

// 初始化数据
onMounted(() => {
  loadProfileData()
})

const loadProfileData = () => {
  const savedAvatar = localStorage.getItem(`user_avatar_${userStore.userId}`)

  profileData.value = {
    username: userStore.username || '',
    nickname: userStore.nickname || '',
    email: userStore.email || '',
    phone: userStore.phone || '',
    role: userStore.userRole || '',
    avatar: savedAvatar || userStore.avatar || '',
    bio: userStore.bio || '',
    createdAt: userStore.createdAt || new Date()
  }
}

const handleAvatarChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    if (file.size > 10 * 1024 * 1024) {
      alert('头像文件大小不能超过10MB')
      return
    }

    if (!file.type.startsWith('image/')) {
      alert('请选择图片文件')
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      const avatarData = e.target.result
      profileData.value.avatar = avatarData

      if (userStore.userId) {
        localStorage.setItem(`user_avatar_${userStore.userId}`, avatarData)
      }
    }
    reader.readAsDataURL(file)
  }
}

const saveProfile = async () => {
  try {
    if (userStore.userId && profileData.value.avatar) {
      localStorage.setItem(`user_avatar_${userStore.userId}`, profileData.value.avatar)
    }
    alert('个人资料保存成功！')
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败，请重试！')
  }
}

const updatePassword = async () => {
  if (!passwordData.value.currentPassword) {
    alert('请输入当前密码')
    return
  }
  if (!passwordData.value.newPassword) {
    alert('请输入新密码')
    return
  }
  if (passwordData.value.newPassword !== passwordData.value.confirmPassword) {
    alert('两次输入的密码不一致')
    return
  }
  if (passwordData.value.newPassword.length < 6) {
    alert('新密码长度不能少于6位')
    return
  }

  try {
    const response = await http.post('/api/users/users/update_password/', {
      userid: userStore.userId,
      current_password: passwordData.value.currentPassword,
      new_password: passwordData.value.newPassword,
      confirm_password: passwordData.value.confirmPassword
    })

    if (response.data.code === 0) {
      alert('密码更新成功！')
      passwordData.value = {
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      }
    } else {
      alert(response.data.message || '密码更新失败')
    }
  } catch (error) {
    console.error('密码更新失败:', error)
    if (error.response && error.response.data && error.response.data.message) {
      alert(error.response.data.message)
    } else {
      alert('密码更新失败，请重试！')
    }
  }
}

const getRoleDisplay = (role) => {
  const roleMap = {
    'admin': '管理员',
    'super_admin': '超级管理员',
    'user': '普通用户',
    'editor': '编辑',
    'guest': '游客'
  }
  return roleMap[role] || role
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const clearAvatarCache = () => {
  if (userStore.userId) {
    localStorage.removeItem(`user_avatar_${userStore.userId}`)
  }
}

const resetAvatar = () => {
  profileData.value.avatar = '/public/favicon.ico'
  clearAvatarCache()
  alert('头像已重置为默认头像')
}
</script>

<style scoped>
.center-view {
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

/* 容器 */
.center-container {
  display: grid;
  gap: 24px;
}

/* 信息卡片 */
.info-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.info-card:hover {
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

/* 头像区域 */
.avatar-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 32px;
  padding: 24px;
  background: linear-gradient(135deg, #f8f9fa 0%, #eef2f7 100%);
  border-radius: 16px;
}

.avatar-wrapper {
  position: relative;
  margin-bottom: 16px;
}

.avatar-img {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid white;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.avatar-badge {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.avatar-actions {
  display: flex;
  gap: 12px;
}

.btn-upload, .btn-reset {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-upload {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
}

.btn-upload:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-reset {
  background: white;
  color: #e53e3e;
  border: 1px solid #fed7d7;
}

.btn-reset:hover {
  background: #fff5f5;
}

/* 表单网格 */
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.form-item {
  display: flex;
  flex-direction: column;
}

.form-item.full-width {
  grid-column: 1 / -1;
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
.form-item textarea {
  padding: 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  transition: all 0.3s ease;
  background: white;
}

.form-item input:focus,
.form-item textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-item .input-disabled {
  background: #f7fafc;
  color: #718096;
  cursor: not-allowed;
}

.form-item textarea {
  resize: vertical;
  min-height: 100px;
}

.card-actions {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.4);
}

/* 安全设置列表 */
.security-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.security-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.security-item:hover {
  background: #edf2f7;
}

.security-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.security-icon {
  width: 44px;
  height: 44px;
  background: white;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.security-text h4 {
  margin: 0 0 4px;
  color: #2d3748;
  font-size: 15px;
  font-weight: 600;
}

.security-text p {
  margin: 0;
  color: #718096;
  font-size: 13px;
}

/* 开关样式 */
.toggle-switch {
  position: relative;
  display: inline-block;
  width: 52px;
  height: 28px;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #cbd5e0;
  border-radius: 28px;
  transition: 0.3s;
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 22px;
  width: 22px;
  left: 3px;
  bottom: 3px;
  background: white;
  border-radius: 50%;
  transition: 0.3s;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
}

input:checked + .toggle-slider {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

input:checked + .toggle-slider:before {
  transform: translateX(24px);
}

/* 登录记录列表 */
.records-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.record-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: #f8fafc;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.record-item:hover {
  background: #edf2f7;
}

.record-icon {
  font-size: 20px;
}

.record-content {
  flex: 1;
}

.record-device {
  color: #2d3748;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}

.record-location {
  color: #718096;
  font-size: 13px;
}

.record-meta {
  text-align: right;
}

.record-time {
  color: #718096;
  font-size: 12px;
  margin-bottom: 4px;
}

.record-status {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
}

.record-status.current {
  background: linear-gradient(135deg, #c6f6d5 0%, #9ae6b4 100%);
  color: #22543d;
}

.record-status.history {
  background: #edf2f7;
  color: #718096;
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
  
  .security-item {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }
  
  .security-info {
    flex-direction: column;
  }
  
  .record-item {
    flex-direction: column;
    text-align: center;
  }
  
  .record-meta {
    text-align: center;
  }
}
</style>
