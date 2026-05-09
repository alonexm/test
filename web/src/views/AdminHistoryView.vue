<template>
  <div class="history-view">
    <div class="view-header">
      <h3>模型预测历史</h3>
      <div class="header-actions">
        <div class="search-container">
          <div class="search-input-wrapper">
            <span class="search-icon">🔍</span>
            <input type="text" v-model="searchKeyword" placeholder="搜索输入内容、结果或备注..." class="search-input"
              @input="onSearch">
            <button v-if="searchKeyword" class="clear-search" @click="clearSearch">×</button>
          </div>
        </div>
        <button class="btn-refresh" @click="refreshData">刷新</button>
      </div>
    </div>

    <div v-if="searchKeyword" class="search-info">
      <span>搜索关键词: "{{ searchKeyword }}" | 找到 {{ filteredAndSortedRecords.length }} 条记录</span>
    </div>

    <div class="history-table">
      <table>
        <thead>
          <tr>
            <th class="sortable" @click="sortBy('id')" :class="{ 'sorted': sortField === 'id' }">
              ID
              <span class="sort-indicator">
                <i v-if="sortField === 'id'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('input')" :class="{ 'sorted': sortField === 'input' }">
              输入内容
              <span class="sort-indicator">
                <i v-if="sortField === 'input'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('result')" :class="{ 'sorted': sortField === 'result' }">
              结果
              <span class="sort-indicator">
                <i v-if="sortField === 'result'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th v-if="category !== 'algorithm'">图片</th>
            <th v-if="category !== 'algorithm'">视频</th>
            <th class="sortable" @click="sortBy('comment')" :class="{ 'sorted': sortField === 'comment' }">
              备注
              <span class="sort-indicator">
                <i v-if="sortField === 'comment'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('datatime')" :class="{ 'sorted': sortField === 'datatime' }">
              创建时间
              <span class="sort-indicator">
                <i v-if="sortField === 'datatime'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="record in filteredAndSortedRecords" :key="record.id">
            <td>{{ record.id }}</td>
            <td class="input-cell">{{ record.input }}</td>
            <td class="result-cell">{{ record.result }}</td>
            <td v-if="category !== 'algorithm'" class="media-cell">
              <div v-if="record.image" class="media-preview">
                <img :src="record.image" alt="预览图片" class="preview-image" @click="viewImage(record.image)">
                <a :href="record.image" target="_blank" class="media-link">查看</a>
              </div>
              <span v-else class="no-media">无</span>
            </td>
            <td v-if="category !== 'algorithm'" class="media-cell">
              <div v-if="record.video" class="media-preview">
                <video :src="record.video" class="preview-video" controls></video>
                <a :href="record.video" target="_blank" class="media-link">查看</a>
              </div>
              <span v-else class="no-media">无</span>
            </td>
            <td class="comment-cell">{{ record.comment }}</td>
            <td>{{ record.datatime }}</td>
            <td>
              <div class="action-buttons">
                <button class="btn-delete" @click="deleteRecord(record.id)" :disabled="loading">删除</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="filteredAndSortedRecords.length === 0 && !loading" class="empty-state">
      <p v-if="searchKeyword">未找到匹配 "{{ searchKeyword }}" 的记录</p>
      <p v-else>暂无预测记录</p>
    </div>

    <div v-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>

    <!-- 分页控件 -->
    <div v-if="totalCount > 0" class="pagination">
      <button class="btn-page" @click="goToPage(currentPage - 1)" :disabled="!hasPrevious || loading">
        上一页
      </button>
      <span class="page-info">
        第 {{ currentPage }} 页，共 {{ totalPages }} 页 (总计 {{ totalCount }} 条)
      </span>
      <button class="btn-page" @click="goToPage(currentPage + 1)" :disabled="!hasNext || loading">
        下一页
      </button>
    </div>

    <!-- 图片预览模态框 -->
    <div v-if="imageModalVisible" class="image-modal" @click="closeImageModal">
      <div class="modal-content" @click.stop>
        <img :src="selectedImage" alt="图片预览" class="modal-image">
        <button class="modal-close" @click="closeImageModal">×</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import http from '@/utils/http';

const category = "";

const records = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalCount = ref(0)
const nextUrl = ref(null)
const previousUrl = ref(null)
const imageModalVisible = ref(false)
const selectedImage = ref('')

// 排序相关状态
const sortField = ref('')
const sortOrder = ref('asc') // 'asc' 或 'desc'

// 搜索相关状态
const searchKeyword = ref('')

// 计算属性
const totalPages = computed(() => {
  return Math.ceil(totalCount.value / 10) // 假设每页10条
})

const hasNext = computed(() => {
  return nextUrl.value !== null
})

const hasPrevious = computed(() => {
  return previousUrl.value !== null
})

// 搜索过滤后的记录
const filteredRecords = computed(() => {
  if (!searchKeyword.value) {
    return records.value
  }

  const keyword = searchKeyword.value.toLowerCase()
  return records.value.filter(record => {
    const inputMatch = String(record.input || '').toLowerCase().includes(keyword)
    const resultMatch = String(record.result || '').toLowerCase().includes(keyword)
    const commentMatch = String(record.comment || '').toLowerCase().includes(keyword)
    return inputMatch || resultMatch || commentMatch
  })
})

// 排序并搜索后的记录
const filteredAndSortedRecords = computed(() => {
  const recordsToSort = filteredRecords.value

  if (!sortField.value) {
    return recordsToSort
  }

  const sorted = [...recordsToSort].sort((a, b) => {
    let aValue = a[sortField.value]
    let bValue = b[sortField.value]

    // 处理空值
    if (aValue === null || aValue === undefined) aValue = ''
    if (bValue === null || bValue === undefined) bValue = ''

    // 根据字段类型进行不同的处理
    if (sortField.value === 'id') {
      // ID字段按数字排序
      aValue = Number(aValue) || 0
      bValue = Number(bValue) || 0
    } else if (sortField.value === 'datatime') {
      // 时间字段转换为Date对象进行比较
      aValue = new Date(aValue)
      bValue = new Date(bValue)
    } else {
      // 其他字段（input, result, comment）转换为字符串进行比较
      aValue = String(aValue).toLowerCase()
      bValue = String(bValue).toLowerCase()
    }

    let comparison = 0
    if (aValue > bValue) {
      comparison = 1
    } else if (aValue < bValue) {
      comparison = -1
    }

    return sortOrder.value === 'asc' ? comparison : -comparison
  })

  return sorted
})

// 排序函数
const sortBy = (field) => {
  if (sortField.value === field) {
    // 如果点击的是当前排序字段，切换排序顺序
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    // 如果点击的是新字段，设置为该字段并默认升序
    sortField.value = field
    sortOrder.value = 'asc'
  }
}

// 搜索功能
const onSearch = () => {
  // 搜索是在本地数据中进行，不需要重新请求服务器
  console.log('搜索关键词:', searchKeyword.value)
}

const clearSearch = () => {
  searchKeyword.value = ''
  console.log('清除搜索')
}

// 获取数据
const fetchData = async (page = 1) => {
  loading.value = true
  try {
    const response = await http.get(`/api/history/history/?page=${page}`, {
      headers: {
        'accept': 'application/json'
      }
    })

    if (response.data) {
      totalCount.value = response.data.count
      nextUrl.value = response.data.next
      previousUrl.value = response.data.previous

      if (response.data.results && response.data.results.code === 0) {
        records.value = response.data.results.data
      } else {
        console.error('API返回错误:', response.data.results?.message)
        records.value = []
      }
    }
  } catch (error) {
    console.error('获取历史记录失败:', error)
    records.value = []
  } finally {
    loading.value = false
  }
}

// 刷新数据
const refreshData = () => {
  fetchData(currentPage.value)
}

// 删除记录
const deleteRecord = async (id) => {
  if (!confirm('确定要删除这条预测记录吗？')) {
    return
  }

  loading.value = true
  try {
    await http.delete(`/api/history/history/${id}/`, {
      headers: {
        'accept': 'application/json'
      }
    })

    // 删除成功后刷新数据
    await fetchData(currentPage.value)
    console.log('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败，请重试')
  } finally {
    loading.value = false
  }
}

// 分页导航
const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    fetchData(page)
  }
}

// 图片预览功能
const viewImage = (imageUrl) => {
  selectedImage.value = imageUrl
  imageModalVisible.value = true
}

const closeImageModal = () => {
  imageModalVisible.value = false
  selectedImage.value = ''
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.history-view {
  padding: 20px;
}

.view-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.view-header h3 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.filter-select {
  padding: 6px 12px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  background: white;
  color: #333;
}

.btn-refresh {
  padding: 6px 16px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-refresh:hover {
  background: #40a9ff;
}

.history-table {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 16px 12px;
  text-align: left;
  border-bottom: 1px solid #f0f0f0;
}

th {
  background: #fafafa;
  font-weight: 500;
  color: #333;
}

.input-cell,
.result-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  color: #666;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-success {
  background: #f6ffed;
  color: #52c41a;
  border: 1px solid #b7eb8f;
}

.status-failed {
  background: #fff2f0;
  color: #ff4d4f;
  border: 1px solid #ffccc7;
}

.status-processing {
  background: #fffbe6;
  color: #faad14;
  border: 1px solid #ffe58f;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.btn-view,
.btn-delete {
  padding: 4px 8px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background 0.3s;
}

.btn-view {
  background: #1890ff;
  color: white;
}

.btn-view:hover {
  background: #40a9ff;
}

.btn-delete {
  background: #ff4d4f;
  color: white;
}

.btn-delete:hover {
  background: #ff7875;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

@media (max-width: 1200px) {

  .input-cell,
  .result-cell {
    max-width: 150px;
  }
}

@media (max-width: 768px) {
  .history-table {
    overflow-x: auto;
  }

  table {
    min-width: 800px;
  }
}

.sortable {
  cursor: pointer;
  user-select: none;
  position: relative;
  transition: background-color 0.2s;
}

.sortable:hover {
  background-color: #f5f5f5;
}

.sortable.sorted {
  background-color: #e6f3ff;
}

.sort-indicator {
  display: inline-block;
  margin-left: 8px;
  width: 12px;
  text-align: center;
}

.arrow-up,
.arrow-down,
.arrow-default {
  display: inline-block;
  width: 0;
  height: 0;
  vertical-align: middle;
}

.arrow-up {
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-bottom: 6px solid #1890ff;
}

.arrow-down {
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-top: 6px solid #1890ff;
}

.arrow-default {
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-top: 6px solid transparent;
  border-bottom: 6px solid transparent;
  position: relative;
}

.arrow-default::before {
  content: '';
  position: absolute;
  top: -3px;
  left: -3px;
  border-left: 3px solid transparent;
  border-right: 3px solid transparent;
  border-bottom: 4px solid #ccc;
}

.arrow-default::after {
  content: '';
  position: absolute;
  top: 0px;
  left: -3px;
  border-left: 3px solid transparent;
  border-right: 3px solid transparent;
  border-top: 4px solid #ccc;
}

.media-cell {
  max-width: 150px;
}

.media-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.preview-image {
  width: 80px;
  height: 60px;
  object-fit: cover;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid #ddd;
}

.preview-video {
  width: 120px;
  height: 80px;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.media-link {
  font-size: 12px;
  color: #1890ff;
  text-decoration: none;
}

.media-link:hover {
  text-decoration: underline;
}

.no-media {
  color: #999;
  font-style: italic;
}

.input-cell,
.result-cell,
.comment-cell {
  max-width: 200px;
  word-wrap: break-word;
  word-break: break-all;
}

.loading-state {
  text-align: center;
  padding: 40px;
  color: #666;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
  padding: 20px;
}

.btn-page {
  padding: 8px 16px;
  border: 1px solid #d9d9d9;
  background: #fff;
  color: #333;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-page:hover:not(:disabled) {
  border-color: #1890ff;
  color: #1890ff;
}

.btn-page:disabled {
  background: #f5f5f5;
  color: #ccc;
  cursor: not-allowed;
}

.page-info {
  color: #666;
  font-size: 14px;
}

.search-container {
  display: flex;
  align-items: center;
  margin-right: 10px;
}

.search-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 12px;
  color: #999;
  font-size: 14px;
  z-index: 1;
}

.search-input {
  padding: 8px 12px;
  padding-left: 35px;
  /* Space for search icon */
  padding-right: 35px;
  /* Space for clear button */
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 14px;
  width: 250px;
  transition: all 0.3s;
}

.search-input:focus {
  border-color: #1890ff;
  box-shadow: 0 0 5px rgba(24, 144, 255, 0.5);
  outline: none;
}

.search-input::placeholder {
  color: #bbb;
}

.clear-search {
  position: absolute;
  right: 8px;
  background: none;
  border: none;
  color: #999;
  font-size: 18px;
  cursor: pointer;
  padding: 0;
  line-height: 1;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.2s;
}

.clear-search:hover {
  background-color: #f0f0f0;
  color: #666;
}

.search-info {
  text-align: center;
  margin-bottom: 10px;
  color: #666;
  font-size: 14px;
}

.image-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  position: relative;
  max-width: 90%;
  max-height: 90%;
}

.modal-image {
  max-width: 100%;
  max-height: 100%;
  border-radius: 8px;
}

.modal-close {
  position: absolute;
  top: -40px;
  right: 0;
  background: none;
  border: none;
  color: white;
  font-size: 30px;
  cursor: pointer;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-close:hover {
  background-color: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
}
</style>