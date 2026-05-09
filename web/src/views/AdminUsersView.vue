<template>
  <div class="users-view">
    <div class="section-header">
      <div class="header-left">
        <h3>👥 用户管理</h3>
        <p class="header-desc">管理系统用户账户和权限设置</p>
      </div>
      <div class="header-actions">
        <div class="search-box">
          <div class="search-icon">🔍</div>
          <input type="text" v-model="searchKeyword" placeholder="搜索用户名或邮箱..." @input="handleSearch" />
          <div class="search-clear" v-if="searchKeyword" @click="searchKeyword = ''; handleSearch()">✕</div>
        </div>
        <button v-if="canManageUsers" class="add-btn" @click="showAddUser = true">
          <span class="btn-icon">✨</span> 添加用户
        </button>
      </div>
    </div>

    <!-- 用户统计 -->
    <div class="user-stats">
      <div class="stat-card total-users">
        <div class="stat-icon">👥</div>
        <div class="stat-content">
          <span class="stat-value">{{ filteredUsers.length }}</span>
          <span class="stat-label">总用户数</span>
        </div>
        <div class="stat-trend up">+12%</div>
      </div>
      <div class="stat-card admin-users">
        <div class="stat-icon">👑</div>
        <div class="stat-content">
          <span class="stat-value">{{ adminUsersCount }}</span>
          <span class="stat-label">管理员</span>
        </div>
        <div class="stat-trend up">+2</div>
      </div>
      <div class="stat-card editor-users">
        <div class="stat-icon">✏️</div>
        <div class="stat-content">
          <span class="stat-value">{{ editorUsersCount }}</span>
          <span class="stat-label">编辑者</span>
        </div>
        <div class="stat-trend up">+5</div>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <div class="loading-spinner"></div>
      <p>正在加载用户数据...</p>
    </div>

    <!-- 用户列表 -->
    <div v-else class="table-container">
      <div class="table-header">
        <h4>📊 用户列表</h4>
        <div class="table-info">共 {{ filteredUsers.length }} 个用户</div>
      </div>
      <table class="users-table">
        <thead>
          <tr>
            <th>🆔 用户ID</th>
            <th>👤 用户名</th>
            <th>📧 邮箱</th>
            <th>🏷️ 角色</th>
            <th>📅 创建时间</th>
            <th>⚙️ 操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in paginatedUsers" :key="user.id">
            <td>{{ user.id }}</td>
            <td>
              <div class="user-info">
                <div class="user-avatar">{{ user.username.charAt(0).toUpperCase() }}</div>
                <span>{{ user.username }}</span>
              </div>
            </td>
            <td>{{ user.email || '未设置' }}</td>
            <td>
              <span class="role-tag" :class="user.role">{{ getRoleLabel(user.role) }}</span>
            </td>
            <td>{{ formatDate(user.create_time) }}</td>
            <td>
              <div class="action-buttons">
                <button v-if="canManageUsers" class="edit-btn" @click="editUser(user)">
                  <span class="btn-icon">✏️</span> 编辑
                </button>
                <button v-if="canManageUsers" class="delete-btn" @click="deleteUser(user)"
                  :disabled="user.id === currentUserId">
                  <span class="btn-icon">🗑️</span> 删除
                </button>
                <span v-if="!canManageUsers" class="no-permission">🚫 无权限操作</span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="!loading">
      <button class="page-btn prev-btn" :disabled="currentPage === 1" @click="currentPage--">
        <span class="btn-icon">⬅️</span> 上一页
      </button>
      <div class="page-info">
        <span class="current-page">{{ currentPage }}</span>
        <span class="page-separator">/</span>
        <span class="total-pages">{{ totalPages }}</span>
        <span class="page-text">页</span>
      </div>
      <button class="page-btn next-btn" :disabled="currentPage === totalPages" @click="currentPage++">
        下一页 <span class="btn-icon">➡️</span>
      </button>
    </div>

    <!-- 添加用户模态框 -->
    <div v-if="showAddUser" class="modal-overlay" @click="showAddUser = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h4>✨ 添加新用户</h4>
          <button class="close-btn" @click="showAddUser = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="newUser.username" placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="newUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="newUser.role">
              <option v-for="role in roles" :key="role.role" :value="role.role">
                {{ role.display_name }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>初始密码</label>
            <input type="password" v-model="newUser.password" placeholder="请输入初始密码" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showAddUser = false">
            <span class="btn-icon">❌</span> 取消
          </button>
          <button class="confirm-btn" @click="addUser" :disabled="isSubmitting">
            <span class="btn-icon">{{ isSubmitting ? '⏳' : '✅' }}</span>
            {{ isSubmitting ? '添加中...' : '确认添加' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 编辑用户模态框 -->
    <div v-if="showEditUser" class="modal-overlay" @click="showEditUser = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h4>✏️ 编辑用户</h4>
          <button class="close-btn" @click="showEditUser = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="editingUser.username" placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="editingUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="editingUser.role">
              <option v-for="role in roles" :key="role.role" :value="role.role">
                {{ role.display_name }}
              </option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showEditUser = false">
            <span class="btn-icon">❌</span> 取消
          </button>
          <button class="confirm-btn" @click="updateUser" :disabled="isSubmitting">
            <span class="btn-icon">{{ isSubmitting ? '⏳' : '💾' }}</span>
            {{ isSubmitting ? '更新中...' : '确认更新' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import http from '@/utils/http'

const userStore = useUserStore()

// 响应式数据
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const showAddUser = ref(false)
const showEditUser = ref(false)
const loading = ref(false)
const isSubmitting = ref(false)

const users = ref([])
const currentUserId = computed(() => userStore.userId)

// 权限控制
const isAdmin = computed(() => userStore.userRole === 'admin')
const canManageUsers = computed(() => ['admin'].includes(userStore.userRole));

const roles = [
  { role: 'admin', display_name: '管理员' },
  { role: 'user', display_name: '用户' }
];

const newUser = ref({
  username: '',
  email: '',
  role: 'editor',
  password: ''
});

const editingUser = ref({
  id: null,
  username: '',
  email: '',
  role: 'editor'
});

// 计算属性
const filteredUsers = computed(() => {
  if (!searchKeyword.value) return users.value
  return users.value.filter(user =>
    user.username.includes(searchKeyword.value) ||
    (user.email && user.email.includes(searchKeyword.value))
  )
})

const totalPages = computed(() => {
  return Math.ceil(filteredUsers.value.length / pageSize.value)
})

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredUsers.value.slice(start, end)
})

const adminUsersCount = computed(() => {
  return users.value.filter(user => user.role === 'admin').length
})

const editorUsersCount = computed(() => {
  return users.value.filter(user => user.role === 'editor').length
})

// API方法
const fetchUsers = async () => {
  try {
    loading.value = true
    const response = await http.get('/api/users/users/')
    if (response.data.code === 0) {
      users.value = response.data.data
    } else {
      console.error('获取用户列表失败:', response.data.message)
      alert('获取用户列表失败: ' + response.data.message)
    }
  } catch (error) {
    console.error('获取用户列表失败:', error)
    alert('获取用户列表失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const createUser = async (userData) => {
  try {
    const response = await http.post('/api/users/users/', userData)
    if (response.data.code === 0) {
      return response.data.data
    } else {
      throw new Error(response.data.message)
    }
  } catch (error) {
    throw error
  }
}

const updateUserData = async (userId, userData) => {
  try {
    const response = await http.put(`/api/users/users/${userId}/`, userData)
    return response.data
  } catch (error) {
    throw error
  }
}

const deleteUserData = async (userId) => {
  try {
    await http.delete(`/api/users/users/${userId}/`)
  } catch (error) {
    throw error
  }
}

// 方法
const handleSearch = () => {
  currentPage.value = 1
}

const getRoleLabel = (role) => {
  const roleObj = roles.find(r => r.role === role)
  return roleObj ? roleObj.display_name : role
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const editUser = (user) => {
  editingUser.value = {
    id: user.id,
    username: user.username,
    email: user.email || '',
    role: user.role
  }
  showEditUser.value = true
}

const deleteUser = async (user) => {
  if (user.id === currentUserId.value) {
    alert('不能删除当前登录的用户')
    return
  }

  if (confirm(`确定要删除用户 ${user.username} 吗？此操作不可恢复！`)) {
    try {
      await deleteUserData(user.id)
      await fetchUsers() // 重新获取用户列表
      alert('用户删除成功')
    } catch (error) {
      console.error('删除用户失败:', error)
      alert('删除用户失败，请稍后重试')
    }
  }
}

const addUser = async () => {
  if (!newUser.value.username || !newUser.value.email || !newUser.value.password) {
    alert('请填写完整信息')
    return
  }

  try {
    isSubmitting.value = true
    await createUser({
      username: newUser.value.username,
      email: newUser.value.email,
      password: newUser.value.password,
      role: newUser.value.role
    })

    // 重置表单
    newUser.value = {
      username: '',
      email: '',
      role: 'editor',
      password: ''
    }

    showAddUser.value = false
    await fetchUsers() // 重新获取用户列表
    alert('用户添加成功')
  } catch (error) {
    console.error('添加用户失败:', error)
    alert('添加用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

const updateUser = async () => {
  if (!editingUser.value.username || !editingUser.value.email) {
    alert('请填写完整信息')
    return
  }

  try {
    isSubmitting.value = true
    await updateUserData(editingUser.value.id, {
      username: editingUser.value.username,
      email: editingUser.value.email,
      role: editingUser.value.role
    })

    showEditUser.value = false
    await fetchUsers() // 重新获取用户列表
    alert('用户更新成功')
  } catch (error) {
    console.error('更新用户失败:', error)
    alert('更新用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  console.log('UsersView mounted')
  fetchUsers()
})
</script>
<style scoped>
/* 整体布局 */
.users-view {
    padding: 0;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    padding: 20px;
  }
  
  /* 页面头部 */
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 32px;
    padding: 24px 32px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
  }
  
  .header-left h3 {
    margin: 0 0 8px 0;
    color: #2d3748;
    font-size: 28px;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  
  .header-desc {
    margin: 0;
    color: #718096;
    font-size: 16px;
    font-weight: 400;
  }
  
  .header-actions {
    display: flex;
    align-items: center;
    gap: 20px;
  }
  
  /* 搜索框样式 */
  .search-box {
    position: relative;
    display: flex;
    align-items: center;
    background: white;
    border-radius: 50px;
    padding: 4px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    transition: all 0.3s ease;
  }
  
  .search-box:focus-within {
    box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
    transform: translateY(-2px);
  }
  
  .search-icon {
    padding: 12px 16px;
    color: #718096;
    font-size: 16px;
  }
  
  .search-box input {
    padding: 12px 16px;
    border: none;
    outline: none;
    background: transparent;
    width: 280px;
    font-size: 16px;
    color: #2d3748;
  }
  
  .search-box input::placeholder {
    color: #a0aec0;
  }
  
  .search-clear {
    padding: 8px 12px;
    color: #a0aec0;
    cursor: pointer;
    border-radius: 50%;
    transition: all 0.3s ease;
  }
  
  .search-clear:hover {
    background: #f7fafc;
    color: #e53e3e;
  }
  
  /* 添加按钮 */
  .add-btn {
    padding: 12px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 50px;
    cursor: pointer;
    font-size: 16px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  }
  
  .add-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
  }
  
  .btn-icon {
    font-size: 18px;
  }
  
  /* 统计卡片 */
  .user-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 24px;
    margin-bottom: 32px;
  }
  
  .stat-card {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
  }
  
  .stat-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
  
  .stat-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
  }
  
  .stat-card.total-users::before {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
  
  .stat-card.admin-users::before {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  }
  
  .stat-card.editor-users::before {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  }
  
  .stat-icon {
    font-size: 32px;
    margin-bottom: 16px;
    display: block;
  }
  
  .stat-content {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  
  .stat-value {
    font-size: 36px;
    font-weight: 700;
    color: #2d3748;
    line-height: 1;
  }
  
  .stat-label {
    font-size: 16px;
    color: #718096;
    font-weight: 500;
  }
  
  .stat-trend {
    position: absolute;
    top: 20px;
    right: 20px;
    padding: 4px 12px;
    background: rgba(72, 187, 120, 0.1);
    color: #48bb78;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 600;
  }
  
  .stat-trend.up {
    background: rgba(72, 187, 120, 0.1);
    color: #48bb78;
  }
  
  .stat-trend.down {
    background: rgba(245, 101, 101, 0.1);
    color: #f56565;
  }
  
  /* 加载状态 */
  .loading {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
  }
  
  .loading-spinner {
    width: 50px;
    height: 50px;
    border: 4px solid rgba(102, 126, 234, 0.1);
    border-top: 4px solid #667eea;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-bottom: 20px;
  }
  
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
  
  .loading p {
    margin: 0;
    color: #718096;
    font-size: 18px;
    font-weight: 500;
  }
  
  /* 表格容器 */
  .table-container {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
    overflow: hidden;
    margin-bottom: 32px;
  }
  
  .table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 32px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
    border-bottom: 1px solid rgba(102, 126, 234, 0.1);
  }
  
  .table-header h4 {
    margin: 0;
    color: #2d3748;
    font-size: 20px;
    font-weight: 600;
  }
  
  .table-info {
    color: #718096;
    font-size: 14px;
    font-weight: 500;
  }
  
  .users-table {
    width: 100%;
    border-collapse: collapse;
  }
  
  .users-table th,
  .users-table td {
    padding: 20px 32px;
    text-align: left;
    border-bottom: 1px solid rgba(102, 126, 234, 0.05);
  }
  
  .users-table th {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
    font-weight: 600;
    color: #4a5568;
    font-size: 16px;
    position: sticky;
    top: 0;
    z-index: 10;
  }
  
  .users-table tbody tr {
    transition: all 0.3s ease;
  }
  
  .users-table tbody tr:hover {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.03) 0%, rgba(118, 75, 162, 0.03) 100%);
    transform: translateX(4px);
  }
  
  .user-info {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  
  .user-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 700;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  }
  
  .role-tag {
    padding: 6px 16px;
    border-radius: 50px;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  
  .role-tag.admin {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(240, 147, 251, 0.3);
  }
  
  .role-tag.super_admin {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3);
  }
  
  .role-tag.user {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(67, 233, 123, 0.3);
  }
  
  .role-tag.editor {
    background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(250, 112, 154, 0.3);
  }
  
  .action-buttons {
    display: flex;
    gap: 8px;
  }
  
  .edit-btn,
  .delete-btn {
    padding: 8px 16px;
    border: none;
    border-radius: 50px;
    cursor: pointer;
    font-size: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 4px;
    transition: all 0.3s ease;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  
  .edit-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  }
  
  .edit-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  }
  
  .delete-btn {
    background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
    color: white;
    box-shadow: 0 4px 15px rgba(255, 65, 108, 0.3);
  }
  
  .delete-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(255, 65, 108, 0.4);
  }
  
  .delete-btn:disabled {
    background: linear-gradient(135deg, #a0aec0 0%, #718096 100%);
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
  }
  
  .no-permission {
    color: #a0aec0;
    font-size: 12px;
    font-style: italic;
    display: flex;
    align-items: center;
    gap: 4px;
  }
  
  /* 分页样式 */
  .pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 24px;
    padding: 24px;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
  }
  
  .page-btn {
    padding: 12px 24px;
    border: none;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 50px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  }
  
  .page-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  }
  
  .page-btn:disabled {
    background: linear-gradient(135deg, #a0aec0 0%, #718096 100%);
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
  }
  
  .page-info {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 16px;
    font-weight: 600;
    color: #4a5568;
  }
  
  .current-page {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 8px 16px;
    border-radius: 50px;
    font-size: 16px;
    font-weight: 700;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  }
  
  .page-separator {
    color: #a0aec0;
    font-size: 18px;
    margin: 0 4px;
  }
  
  .total-pages {
    color: #718096;
  }
  
  .page-text {
    color: #718096;
  }
  
  /* 模态框样式 */
  .modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.8) 0%, rgba(118, 75, 162, 0.8) 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    backdrop-filter: blur(10px);
  }
  
  .modal-content {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    width: 500px;
    max-width: 90vw;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(15px);
    overflow: hidden;
  }
  
  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 32px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
    border-bottom: 1px solid rgba(102, 126, 234, 0.1);
  }
  
  .modal-header h4 {
    margin: 0;
    color: #2d3748;
    font-size: 20px;
    font-weight: 600;
  }
  
  .close-btn {
    background: rgba(255, 255, 255, 0.8);
    border: none;
    font-size: 18px;
    cursor: pointer;
    color: #718096;
    padding: 8px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  }
  
  .close-btn:hover {
    background: rgba(255, 65, 108, 0.1);
    color: #ff416c;
    transform: scale(1.1);
  }
  
  .modal-body {
    padding: 32px;
  }
  
  .form-group {
    margin-bottom: 24px;
  }
  
  .form-group label {
    display: block;
    margin-bottom: 8px;
    color: #2d3748;
    font-weight: 600;
    font-size: 14px;
  }
  
  .form-group input,
  .form-group select {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid rgba(102, 126, 234, 0.1);
    border-radius: 12px;
    font-size: 14px;
    background: rgba(255, 255, 255, 0.8);
    transition: all 0.3s ease;
    box-sizing: border-box;
  }
  
  .form-group input:focus,
  .form-group select:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    background: white;
  }
  
  .modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 16px;
    padding: 24px 32px;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
    border-top: 1px solid rgba(102, 126, 234, 0.1);
  }
  
  .cancel-btn {
    padding: 12px 24px;
    border: 2px solid rgba(102, 126, 234, 0.2);
    background: rgba(255, 255, 255, 0.8);
    color: #667eea;
    border-radius: 50px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
  }
  
  .cancel-btn:hover {
    background: rgba(102, 126, 234, 0.1);
    border-color: #667eea;
    transform: translateY(-1px);
  }
  
  .confirm-btn {
    padding: 12px 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 50px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  }
  
  .confirm-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
  }
  
  .confirm-btn:disabled {
    background: linear-gradient(135deg, #a0aec0 0%, #718096 100%);
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
  }
  
  /* 响应式设计 */
  @media (max-width: 768px) {
    .users-view {
      padding: 10px;
    }
    
    .section-header {
      flex-direction: column;
      gap: 20px;
      align-items: stretch;
      padding: 20px;
    }
    
    .header-actions {
      flex-direction: column;
      gap: 16px;
    }
    
    .search-box input {
      width: 240px;
    }
    
    .user-stats {
      grid-template-columns: 1fr;
      gap: 16px;
    }
    
    .table-container {
      overflow-x: auto;
    }
    
    .users-table {
      min-width: 600px;
    }
    
    .users-table th,
    .users-table td {
      padding: 12px 16px;
    }
    
    .pagination {
      flex-direction: column;
      gap: 16px;
    }
    
    .modal-content {
      width: 95vw;
      margin: 20px;
    }
    
    .modal-body {
      padding: 20px;
    }
    
    .modal-footer {
      flex-direction: column;
      gap: 12px;
    }
  }
</style>