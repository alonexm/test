<template>
  <div class="dataset-view">
    <!-- 浮动装饰圆圈 -->
    <div class="floating-circles">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
    </div>
    
    <div class="view-header">
      <div class="header-title">
        <div class="title-icon bounce">🤖</div>
        <h3>AI对话助手</h3>
        <div class="title-decoration"></div>
      </div>
      <div class="header-actions">
        <div class="search-box ripple-container">
          <input type="text" v-model="searchQuery" placeholder="搜索对话记录..." class="search-input" @input="handleSearch">
          <button class="search-btn pulse" @click="handleSearch">
            <span class="icon-rotate">🔍</span>
            搜索
          </button>
        </div>
        <button class="btn-primary glow-effect" @click="clearChatHistory">
          <span class="btn-icon shake">🗑️</span>
          清空历史
        </button>
      </div>
    </div>

    <!-- 控制面板 -->
    <div class="sort-controls gradient-border">
      <div class="control-group">
        <label class="fancy-label">AI模型：</label>
        <div class="select-wrapper slide-up">
          <select v-model="selectedModel" @change="handleModelChange" class="fancy-select">
            <option value="deepseek-chat">DeepSeek Chat</option>
            <option value="deepseek-coder">DeepSeek Coder</option>
          </select>
        </div>
      </div>
      <button class="sort-order-btn flip-card" @click="toggleChatMode">
        <span class="flip-inner">
          <span class="flip-front">{{ chatMode === 'normal' ? '普通模式' : '专业模式' }}</span>
          <span class="flip-back">切换模式</span>
        </span>
      </button>
    </div>

    <!-- AI对话区域 -->
    <div class="chat-container glass-morphism">
      <!-- 聊天消息列表 -->
      <div class="chat-messages" ref="chatMessages">
        <div v-for="message in filteredMessages" :key="message.id" 
            :class="['message-item', message.type, 'slide-in']">
          <div class="message-header">
            <div class="message-avatar bounce-in">
              <div class="avatar-glow">
                <span v-if="message.type === 'user'">👤</span>
                <span v-else>🤖</span>
              </div>
            </div>
            <div class="message-info fade-in">
              <span class="message-sender">{{ message.type === 'user' ? '您' : 'AI助手' }}</span>
              <span class="message-time">{{ formatTime(message.timestamp) }}</span>
            </div>
            <div class="message-actions" v-if="message.type === 'ai'">
              <button class="action-btn copy-btn pop-effect" @click="copyMessage(message.content)">
                <span class="btn-icon spin-on-hover">📋</span>
                <span class="btn-text">复制</span>
              </button>
              <button class="action-btn save-btn pop-effect" @click="saveMessage(message)">
                <span class="btn-icon pulse-on-hover">⭐</span>
                <span class="btn-text">收藏</span>
              </button>
            </div>
          </div>
          
          <div class="message-content">
            <div class="message-text typing-effect" v-html="formatMessage(message.content)"></div>
            <div v-if="message.attachments && message.attachments.length > 0" class="message-attachments">
              <div v-for="attachment in message.attachments" :key="attachment.id" class="attachment-item zoom-in">
                <img v-if="attachment.type === 'image'" :src="attachment.url" alt="附件图片" class="attachment-image">
                <div v-else class="attachment-file">
                  <span class="file-icon">📎</span>
                  <span class="file-name">{{ attachment.name }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 正在输入指示器 -->
        <div v-if="isTyping" class="typing-indicator magical-typing">
          <div class="message-avatar">
            <div class="typing-avatar pulse-glow">🤖</div>
          </div>
          <div class="typing-dots wave-animation">
            <span class="dot"></span>
            <span class="dot"></span>
            <span class="dot"></span>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input-area floating-input">
        <div class="input-container">
          <div class="input-toolbar">
            <button class="toolbar-btn magic-hover" @click="toggleVoiceInput" :class="{ active: isVoiceMode }">
              <span class="icon-bounce">🎤</span>
            </button>
            <button class="toolbar-btn magic-hover" @click="showFileUpload = true">
              <span class="icon-wiggle">📎</span>
            </button>
            <button class="toolbar-btn magic-hover" @click="showEmojiPicker = true">
              <span class="icon-happy">😊</span>
            </button>
            <button class="toolbar-btn magic-hover" @click="showPromptTemplates = true">
              <span class="icon-flip">📝</span>
            </button>
          </div>
          
          <div class="input-wrapper neon-focus">
            <textarea 
              v-model="currentMessage" 
              placeholder="请输入您的问题..." 
              class="chat-input magical-input"
              @keydown.enter="handleEnterKey"
              @input="handleInputChange"
              rows="1"
              ref="messageInput">
            </textarea>
            <button class="send-btn rocket-launch" @click="sendMessage" :disabled="!canSend">
              <span class="send-icon rocket-icon">🚀</span>
            </button>
          </div>

          <!-- 快捷提示模板 -->
          <div v-if="showPromptTemplates" class="prompt-templates card-stack">
            <div class="template-header shimmer">
              <span>常用提示词</span>
              <button class="close-btn rotate-close" @click="showPromptTemplates = false">✕</button>
            </div>
            <div class="template-list">
              <button v-for="template in promptTemplates" :key="template.id" 
                      class="template-item card-hover" @click="useTemplate(template)">
                <span class="template-icon twirl">{{ template.icon }}</span>
                <span class="template-text">{{ template.text }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 对话设置区域 - 独立布局 -->
    <div class="chat-settings-container glass-morphism">
      <div class="sidebar-header rainbow-border">
        <h4 class="glow-text">对话设置</h4>
        <button class="collapse-btn morphing-btn" @click="toggleSidebar">
          <span class="arrow-dance">{{ sidebarCollapsed ? '◀' : '▶' }}</span>
        </button>
      </div>
      
      <div class="chat-settings">
        <div class="setting-item crystal-card">
          <label class="neon-label">消息统计</label>
          <div class="stat-info counter-animation">
            <span class="counter-number">{{ messages.length }}</span>
            <span class="counter-text">条消息</span>
          </div>
        </div>
        
        <div class="setting-item crystal-card">
          <label class="neon-label">快速操作</label>
          <button class="setting-btn liquid-button" @click="startNewChat">
            <span class="btn-icon tornado">🗑️</span>
            <span class="btn-text">清空对话</span>
          </button>
          <button class="setting-btn liquid-button" @click="showSettings = true">
            <span class="btn-icon gear-spin">⚙️</span>
            <span class="btn-text">AI设置</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="filteredMessages.length === 0 && !loading" class="empty-state floating-card">
      <div class="empty-icon breathing">💬</div>
      <p class="empty-text wave-text">{{ searchQuery ? '未找到匹配的对话记录' : '开始与AI助手对话吧！' }}</p>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading magical-loading">
      <div class="loading-icon spinning-galaxy">🤖</div>
      <p class="loading-text sparkle">AI正在思考中...</p>
    </div>

    <!-- 文件上传模态框 -->
    <div v-if="showFileUpload" class="modal-overlay" @click="showFileUpload = false">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h4>上传文件</h4>
          <button class="close-btn" @click="showFileUpload = false">&times;</button>
        </div>
        <div class="modal-body">
          <div class="upload-area" @drop="handleFileDrop" @dragover.prevent>
            <div class="upload-icon">📁</div>
            <p>拖拽文件到此处或点击选择</p>
            <input type="file" multiple @change="handleFileSelect" class="file-input" ref="fileInput">
            <button class="upload-btn" @click="$refs.fileInput?.click()">选择文件</button>
          </div>
          
          <div v-if="uploadedFiles.length > 0" class="uploaded-files">
            <h5>已选择的文件：</h5>
            <div v-for="file in uploadedFiles" :key="file.id" class="file-item">
              <span class="file-name">{{ file.name }}</span>
              <button class="remove-file-btn" @click="removeFile(file.id)">删除</button>
            </div>
          </div>
          
          <div class="form-actions">
            <button type="button" class="btn-cancel" @click="showFileUpload = false">取消</button>
            <button type="button" class="btn-submit" @click="uploadFiles" :disabled="uploadedFiles.length === 0">
              上传
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 设置模态框 -->
    <div v-if="showSettings" class="modal-overlay" @click="showSettings = false">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h4>AI助手设置</h4>
          <button class="close-btn" @click="showSettings = false">&times;</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="saveSettings">
            <div class="form-group">
              <label for="temperature">创造性程度 (Temperature)</label>
              <input id="temperature" type="range" v-model="settings.temperature" 
                     min="0" max="1" step="0.1" class="range-input">
              <span class="range-value">{{ settings.temperature }}</span>
            </div>
            
            <div class="form-group">
              <label for="maxTokens">回复长度限制</label>
              <select id="maxTokens" v-model="settings.maxTokens">
                <option value="512">简短 (512 tokens)</option>
                <option value="1024">中等 (1024 tokens)</option>
                <option value="2048">详细 (2048 tokens)</option>
                <option value="4096">完整 (4096 tokens)</option>
              </select>
            </div>
            
            <div class="form-group">
              <label for="systemPrompt">系统提示词</label>
              <textarea id="systemPrompt" v-model="settings.systemPrompt" 
                        placeholder="输入系统提示词来定制AI的行为..." rows="4"></textarea>
            </div>
            
            <div class="form-actions">
              <button type="button" class="btn-cancel" @click="showSettings = false">取消</button>
              <button type="submit" class="btn-submit">保存设置</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, watch, computed, nextTick } from 'vue';
import http from '@/utils/http';

// DeepSeek API 配置
const DEEPSEEK_CONFIG = {
  // 优先使用环境变量，如果没有则使用默认值（需要替换）
  apiKey: 'sk-529a8ab909e3410db520fffbff5cf9d9',
  baseURL: 'https://api.deepseek.com/v1',
  models: {
    'deepseek-chat': 'deepseek-chat',
    'deepseek-coder': 'deepseek-coder'
  }
}

// 数据状态
const messages = ref([])
const loading = ref(false)
const isTyping = ref(false)
const searchQuery = ref('')

// AI 配置
const selectedModel = ref('deepseek-chat') // 默认使用DeepSeek模型
const chatMode = ref('normal')
const settings = reactive({
  temperature: 0.7,
  maxTokens: 1024,
  systemPrompt: '你是一个智能助手，请友善、准确地回答用户的问题。'
})

// 当前对话
const currentMessage = ref('')

// UI 状态
const sidebarCollapsed = ref(false)
const showFileUpload = ref(false)
const showSettings = ref(false)
const showPromptTemplates = ref(false)
const showEmojiPicker = ref(false)
const isVoiceMode = ref(false)

// 文件上传
const uploadedFiles = ref([])

// 提示词模板
const promptTemplates = ref([
  { id: 1, icon: '💡', text: '请帮我分析这个问题' },
  { id: 2, icon: '📚', text: '请详细解释' },
  { id: 3, icon: '🔍', text: '请总结要点' },
  { id: 4, icon: '💻', text: '请写代码实现' },
  { id: 5, icon: '📝', text: '请改写这段文字' },
  { id: 6, icon: '🌟', text: '请给出建议' }
])

// 计算属性
const filteredMessages = computed(() => {
  if (!searchQuery.value.trim()) {
    return messages.value
  }
  const query = searchQuery.value.toLowerCase().trim()
  return messages.value.filter(message => 
    message.content.toLowerCase().includes(query) ||
    message.sender?.toLowerCase().includes(query)
  )
})

const canSend = computed(() => {
  return currentMessage.value.trim().length > 0 && !loading.value
})

// 方法实现
const handleSearch = () => {
  // 搜索功能已通过计算属性实现
  console.log('搜索对话记录:', searchQuery.value)
}

const clearChatHistory = async () => {
  if (!confirm('确定要清空所有对话历史吗？')) {
    return
  }
  
  try {
    loading.value = true
    // 这里调用API清空历史
    // await http.delete('/api/chat/history/')
    messages.value = []
    chatSessions.value = []
    currentSessionId.value = null
    alert('对话历史已清空')
  } catch (error) {
    console.error('清空历史失败:', error)
    alert('清空失败')
  } finally {
    loading.value = false
  }
}

const handleModelChange = () => {
  console.log('AI模型切换为:', selectedModel.value)
  // 不同模型可能有不同的参数配置
  if (selectedModel.value === 'deepseek-coder') {
    settings.systemPrompt = '你是一个专业的编程助手，擅长代码编写、调试和优化。'
  } else {
    settings.systemPrompt = '你是一个智能助手，请友善、准确地回答用户的问题。'
  }
}

const toggleChatMode = () => {
  chatMode.value = chatMode.value === 'normal' ? 'professional' : 'normal'
  console.log('聊天模式切换为:', chatMode.value)
}

// DeepSeek API 调用函数
const callDeepSeekAPI = async (messageText) => {
  // 简单的对话请求，只包含系统提示词和当前用户消息
  const conversationMessages = [
    {
      role: 'system',
      content: settings.systemPrompt
    },
    {
      role: 'user',
      content: messageText
    }
  ]

  console.log('发送到DeepSeek API的消息:', conversationMessages)

  const response = await fetch(`${DEEPSEEK_CONFIG.baseURL}/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${DEEPSEEK_CONFIG.apiKey}`
    },
    body: JSON.stringify({
      model: selectedModel.value,
      messages: conversationMessages,
      temperature: settings.temperature,
      max_tokens: settings.maxTokens,
      stream: false
    })
  })

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(`DeepSeek API Error: ${response.status} ${response.statusText} - ${errorText}`)
  }

  const data = await response.json()
  
  if (!data.choices || !data.choices[0] || !data.choices[0].message) {
    throw new Error('DeepSeek API返回数据格式错误')
  }
  
  return data.choices[0].message.content
}

const sendMessage = async () => {
  if (!canSend.value) return
  
  // 验证API密钥
  if (!validateAPIKey()) {
    alert('请先配置有效的DeepSeek API Key')
    return
  }
  
  const messageText = currentMessage.value.trim()
  const userMessage = {
    id: Date.now(),
    type: 'user',
    content: messageText,
    timestamp: new Date(),
    attachments: [...uploadedFiles.value]
  }
  
  messages.value.push(userMessage)
  currentMessage.value = ''
  uploadedFiles.value = []
  
  // 滚动到底部
  await nextTick()
  scrollToBottom()
  
  // 显示正在输入
  isTyping.value = true
  
  try {
    // 调用DeepSeek API
    const aiResponse = await callDeepSeekAPI(messageText)
    
    // 添加AI回复
    const aiMessage = {
      id: Date.now() + 1,
      type: 'ai',
      content: aiResponse,
      timestamp: new Date(),
      model: selectedModel.value
    }
    
    messages.value.push(aiMessage)
    
    // 无需保存会话历史
    
  } catch (error) {
    console.error('DeepSeek API调用失败:', error)
    const errorMessage = {
      id: Date.now() + 1,
      type: 'ai',
      content: `抱歉，调用DeepSeek API时出现错误：${error.message}`,
      timestamp: new Date(),
      isError: true
    }
    messages.value.push(errorMessage)
  } finally {
    isTyping.value = false
    await nextTick()
    scrollToBottom()
  }
}

const handleEnterKey = (event) => {
  if (event.shiftKey) {
    // Shift+Enter 换行
    return
  }
  event.preventDefault()
  sendMessage()
}

const handleInputChange = () => {
  // 自动调整textarea高度
  const textarea = document.querySelector('.chat-input')
  if (textarea) {
    textarea.style.height = 'auto'
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px'
  }
}

const scrollToBottom = () => {
  const chatMessages = document.querySelector('.chat-messages')
  if (chatMessages) {
    chatMessages.scrollTop = chatMessages.scrollHeight
  }
}

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

const formatDate = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleDateString('zh-CN', { 
    month: 'short', 
    day: 'numeric' 
  })
}

const formatMessage = (content) => {
  // 简单的markdown渲染
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
}

const copyMessage = async (content) => {
  try {
    await navigator.clipboard.writeText(content)
    alert('已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
    alert('复制失败')
  }
}

const saveMessage = (message) => {
  // 简单的本地收藏功能
  navigator.clipboard.writeText(message.content).then(() => {
    alert('消息已复制到剪贴板')
  }).catch(() => {
    alert('复制失败')
  })
}

// 侧边栏相关
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

// 简化的会话管理（无需历史记录）
const startNewChat = () => {
  messages.value = []
  currentMessage.value = ''
}

// 文件上传相关
const handleFileSelect = (event) => {
  const files = Array.from(event.target.files)
  processFiles(files)
}

const handleFileDrop = (event) => {
  event.preventDefault()
  const files = Array.from(event.dataTransfer.files)
  processFiles(files)
}

const processFiles = (files) => {
  files.forEach(file => {
    if (file.size > 10 * 1024 * 1024) { // 10MB limit
      alert(`文件 ${file.name} 超过10MB限制`)
      return
    }
    
    const fileObj = {
      id: Date.now() + Math.random(),
      name: file.name,
      size: file.size,
      type: file.type.startsWith('image/') ? 'image' : 'file',
      file: file
    }
    
    uploadedFiles.value.push(fileObj)
  })
}

const removeFile = (fileId) => {
  uploadedFiles.value = uploadedFiles.value.filter(f => f.id !== fileId)
}

const uploadFiles = async () => {
  // 提示用户使用 Streamlit 应用上传知识文档
  alert('知识库文档上传功能请使用 AI 助手应用（http://localhost:8510）\n\n在左侧边栏的"知识库管理"中上传文档。')
  showFileUpload.value = false
  uploadedFiles.value = []
}

// 其他功能
const toggleVoiceInput = () => {
  isVoiceMode.value = !isVoiceMode.value
  // 这里可以集成语音识别功能
  console.log('语音输入模式:', isVoiceMode.value)
}

const useTemplate = (template) => {
  currentMessage.value = template.text
  showPromptTemplates.value = false
  
  // 聚焦到输入框
  nextTick(() => {
    const input = document.querySelector('.chat-input')
    if (input) {
      input.focus()
    }
  })
}

const saveSettings = () => {
  console.log('保存设置:', settings)
  showSettings.value = false
  alert('设置已保存')
}

// API密钥验证
const validateAPIKey = () => {
  if (!DEEPSEEK_CONFIG.apiKey || DEEPSEEK_CONFIG.apiKey === 'sk-your-deepseek-api-key-here') {
    console.warn('请配置有效的DeepSeek API Key')
    return false
  }
  return true
}

// 组件挂载
onMounted(() => {
  // 验证API密钥
  if (!validateAPIKey()) {
    const warningMessage = {
      id: Date.now(),
      type: 'ai',
      content: '⚠️ 请先配置DeepSeek API Key才能使用AI对话功能。\n\n配置方法：\n1. 获取DeepSeek API Key\n2. 在.env文件中设置 VITE_DEEPSEEK_API_KEY',
      timestamp: new Date(),
      isError: true
    }
    messages.value.push(warningMessage)
  }
})

// 监听消息变化，自动滚动
watch(() => messages.value.length, () => {
  nextTick(() => {
    scrollToBottom()
  })
})
</script>

<style scoped>
/* 炫酷的AI对话组件样式 */
.dataset-view {
    padding: 20px;
    max-width: 1200px;
    margin: 0 auto;
    position: relative;
    overflow: hidden;
  }
  
  /* 浮动装饰圆圈 */
  .floating-circles {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 0;
  }
  
  .circle {
    position: absolute;
    border-radius: 50%;
    background: linear-gradient(45deg, rgba(138, 43, 226, 0.1), rgba(30, 144, 255, 0.1));
    animation: float 6s ease-in-out infinite;
  }
  
  .circle-1 {
    width: 80px;
    height: 80px;
    top: 10%;
    left: 10%;
    animation-delay: 0s;
  }
  
  .circle-2 {
    width: 120px;
    height: 120px;
    top: 60%;
    right: 10%;
    animation-delay: 2s;
  }
  
  .circle-3 {
    width: 60px;
    height: 60px;
    bottom: 20%;
    left: 70%;
    animation-delay: 4s;
  }
  
  @keyframes float {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-20px) rotate(180deg); }
  }
  
  /* 头部样式 */
  .view-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30px;
    padding: 25px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(240, 248, 255, 0.9));
    border-radius: 20px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    position: relative;
    z-index: 1;
  }
  
  .header-title {
    display: flex;
    align-items: center;
    gap: 15px;
    position: relative;
  }
  
  .title-icon {
    font-size: 32px;
    filter: drop-shadow(0 0 10px rgba(138, 43, 226, 0.3));
  }
  
  .view-header h3 {
    margin: 0;
    background: linear-gradient(135deg, #8a2be2, #1e90ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 28px;
    font-weight: 700;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  }
  
  .title-decoration {
    width: 4px;
    height: 40px;
    background: linear-gradient(to bottom, #8a2be2, #1e90ff);
    border-radius: 2px;
    animation: pulse 2s ease-in-out infinite;
  }
  
  /* 弹跳动画 */
  .bounce {
    animation: bounce 2s infinite;
  }
  
  @keyframes bounce {
    0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-10px); }
    60% { transform: translateY(-5px); }
  }
  
  /* 头部按钮区域 */
  .header-actions {
    display: flex;
    gap: 20px;
    align-items: center;
  }
  
  /* 搜索框波纹效果 */
  .search-box.ripple-container {
    display: flex;
    gap: 0;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 25px;
    overflow: hidden;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
    border: 2px solid transparent;
    background-clip: padding-box;
    position: relative;
  }
  
  .search-box.ripple-container::before {
    content: '';
    position: absolute;
    inset: 0;
    padding: 2px;
    background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #96ceb4);
    border-radius: inherit;
    mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    mask-composite: exclude;
    animation: gradient-rotate 3s linear infinite;
  }
  
  @keyframes gradient-rotate {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
  
  .search-input {
    padding: 12px 20px;
    border: none;
    background: transparent;
    font-size: 14px;
    width: 200px;
    outline: none;
    color: #333;
    font-weight: 500;
  }
  
  .search-input::placeholder {
    color: rgba(0, 0, 0, 0.5);
  }
  
  .search-btn.pulse {
    padding: 12px 20px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    border: none;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
  }
  
  .search-btn.pulse:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
  }
  
  .search-btn.pulse:active {
    transform: scale(0.95);
  }
  
  .icon-rotate {
    animation: rotate 2s linear infinite;
  }
  
  @keyframes rotate {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  
  /* 主要按钮发光效果 */
  .btn-primary.glow-effect {
    padding: 12px 24px;
    background: linear-gradient(135deg, #ff6b6b, #ee5a24);
    color: white;
    border: none;
    border-radius: 25px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
  }
  
  .btn-primary.glow-effect:hover {
    transform: translateY(-3px);
    box-shadow: 0 15px 35px rgba(255, 107, 107, 0.6);
  }
  
  .btn-primary.glow-effect:active {
    transform: scale(0.95);
  }
  
  .btn-primary.glow-effect::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s;
  }
  
  .btn-primary.glow-effect:hover::before {
    left: 100%;
  }
  
  /* 摇摆动画 */
  .shake {
    animation: shake 0.5s ease-in-out infinite alternate;
  }
  
  @keyframes shake {
    0% { transform: rotate(-5deg); }
    100% { transform: rotate(5deg); }
  }
  
  /* 控制面板渐变边框 */
  .sort-controls.gradient-border {
    margin-bottom: 25px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding: 20px 25px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(248, 250, 252, 0.95));
    border-radius: 15px;
    position: relative;
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  }
  
  .sort-controls.gradient-border::before {
    content: '';
    position: absolute;
    inset: 0;
    padding: 2px;
    background: linear-gradient(45deg, #667eea, #764ba2, #f093fb, #f5576c);
    border-radius: inherit;
    mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    mask-composite: exclude;
    animation: gradient-slide 4s ease-in-out infinite;
  }
  
  @keyframes gradient-slide {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
  }
  
  .control-group {
    display: flex;
    align-items: center;
    gap: 15px;
  }
  
  .fancy-label {
    font-weight: 600;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 16px;
  }
  
  /* 选择框包装器滑入效果 */
  .select-wrapper.slide-up {
    position: relative;
    overflow: hidden;
    border-radius: 10px;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
  }
  
  .fancy-select {
    padding: 10px 15px;
    border: none;
    background: linear-gradient(135deg, #f8f9fa, #e9ecef);
    border-radius: 10px;
    font-size: 14px;
    font-weight: 500;
    color: #495057;
    cursor: pointer;
    min-width: 160px;
    transition: all 0.3s ease;
  }
  
  .fancy-select:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
  }
  
  /* 翻转卡片按钮 */
  .sort-order-btn.flip-card {
    background: none;
    border: none;
    cursor: pointer;
    perspective: 1000px;
    width: 120px;
    height: 40px;
  }
  
  .flip-inner {
    position: relative;
    width: 100%;
    height: 100%;
    text-align: center;
    transition: transform 0.6s;
    transform-style: preserve-3d;
    border-radius: 10px;
  }
  
  .flip-card:hover .flip-inner {
    transform: rotateY(180deg);
  }
  
  .flip-front, .flip-back {
    position: absolute;
    width: 100%;
    height: 100%;
    backface-visibility: hidden;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 600;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  }
  
  .flip-front {
    background: linear-gradient(135deg, #56ab2f, #a8e6cf);
    color: white;
  }
  
  .flip-back {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    transform: rotateY(180deg);
  }
  
  /* AI对话容器玻璃形态 */
  .chat-container.glass-morphism {
    display: flex;
    flex-direction: column;
    min-height: 650px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.8), rgba(255, 255, 255, 0.4));
    border-radius: 20px;
    box-shadow: 
      0 15px 35px rgba(0, 0, 0, 0.1),
      inset 0 1px 0 rgba(255, 255, 255, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.3);
    backdrop-filter: blur(15px);
    overflow: hidden;
    position: relative;
    z-index: 1;
    margin-bottom: 25px;
  }
  
  /* 对话设置容器 - 与聊天容器相同样式 */
  .chat-settings-container.glass-morphism {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.8), rgba(255, 255, 255, 0.4));
    border-radius: 20px;
    box-shadow: 
      0 15px 35px rgba(0, 0, 0, 0.1),
      inset 0 1px 0 rgba(255, 255, 255, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.3);
    backdrop-filter: blur(15px);
    overflow: hidden;
    position: relative;
    z-index: 1;
  }
  
  .chat-container.glass-morphism::before,
  .chat-settings-container.glass-morphism::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #f5576c);
    animation: gradient-x 3s ease infinite;
  }
  
  @keyframes gradient-x {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
  }
  
  /* 核心动画效果库 */
  
  /* 滑入动画 */
  .slide-in {
    animation: slideIn 0.6s ease-out;
  }
  
  @keyframes slideIn {
    from { 
      opacity: 0; 
      transform: translateX(-30px); 
    }
    to { 
      opacity: 1; 
      transform: translateX(0); 
    }
  }
  
  /* 弹入动画 */
  .bounce-in {
    animation: bounceIn 0.8s ease-out;
  }
  
  @keyframes bounceIn {
    0% { 
      opacity: 0; 
      transform: scale(0.3); 
    }
    50% { 
      opacity: 1; 
      transform: scale(1.1); 
    }
    100% { 
      opacity: 1; 
      transform: scale(1); 
    }
  }
  
  /* 淡入动画 */
  .fade-in {
    animation: fadeIn 1s ease-out;
  }
  
  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
  
  /* 弹出效果 */
  .pop-effect:active {
    transform: scale(0.95);
    transition: transform 0.1s ease;
  }
  
  /* 悬浮旋转 */
  .spin-on-hover:hover {
    animation: spin 0.5s ease;
  }
  
  @keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  
  /* 悬浮脉冲 */
  .pulse-on-hover:hover {
    animation: pulse 1s ease infinite;
  }
  
  @keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
  }
  
  /* 魔法悬浮效果 */
  .magic-hover {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  }
  
  .magic-hover:hover {
    transform: translateY(-5px) scale(1.1);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  }
  
  /* 图标动画 */
  .icon-bounce:hover {
    animation: iconBounce 0.6s ease;
  }
  
  @keyframes iconBounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
  }
  
  .icon-wiggle:hover {
    animation: wiggle 0.5s ease;
  }
  
  @keyframes wiggle {
    0%, 100% { transform: rotate(0deg); }
    25% { transform: rotate(-10deg); }
    75% { transform: rotate(10deg); }
  }
  
  .icon-happy:hover {
    animation: happy 0.8s ease;
  }
  
  @keyframes happy {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.3) rotate(15deg); }
  }
  
  .icon-flip:hover {
    animation: flip 0.6s ease;
  }
  
  @keyframes flip {
    0% { transform: rotateY(0); }
    100% { transform: rotateY(180deg); }
  }
  
  /* 火箭发射效果 */
  .rocket-launch:hover .rocket-icon {
    animation: rocket 0.8s ease;
  }
  
  @keyframes rocket {
    0% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-20px) rotate(45deg); }
    100% { transform: translateY(0) rotate(0deg); }
  }
  
  /* 消息气泡动画 */
  .message-item.slide-in {
    animation: messageSlide 0.5s ease-out;
  }
  
  @keyframes messageSlide {
    from { 
      opacity: 0; 
      transform: translateY(20px) scale(0.95); 
    }
    to { 
      opacity: 1; 
      transform: translateY(0) scale(1); 
    }
  }
  
  /* 头像发光效果 */
  .avatar-glow {
    border-radius: 50%;
    padding: 5px;
    background: linear-gradient(45deg, #667eea, #764ba2);
    animation: avatarGlow 2s ease-in-out infinite alternate;
  }
  
  @keyframes avatarGlow {
    from { box-shadow: 0 0 10px rgba(102, 126, 234, 0.4); }
    to { box-shadow: 0 0 20px rgba(118, 75, 162, 0.6); }
  }
  
  /* 打字指示器动画 */
  .magical-typing .typing-avatar {
    animation: typingPulse 1.5s ease-in-out infinite;
  }
  
  @keyframes typingPulse {
    0%, 100% { 
      transform: scale(1); 
      filter: brightness(1);
    }
    50% { 
      transform: scale(1.1); 
      filter: brightness(1.2);
    }
  }
  
  .wave-animation .dot {
    animation: wave 1.4s ease-in-out infinite;
  }
  
  .wave-animation .dot:nth-child(1) { animation-delay: 0s; }
  .wave-animation .dot:nth-child(2) { animation-delay: 0.2s; }
  .wave-animation .dot:nth-child(3) { animation-delay: 0.4s; }
  
  @keyframes wave {
    0%, 60%, 100% { 
      transform: translateY(0); 
      background: #667eea;
    }
    30% { 
      transform: translateY(-15px); 
      background: #764ba2;
    }
  }
  
  /* 聊天消息区域 */
  .chat-messages {
    flex: 1;
    padding: 25px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 20px;
    max-height: calc(100vh - 450px);
    background: transparent;
  }
  
  /* 炫酷消息气泡 */
  .message-item {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 20px;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(255, 255, 255, 0.7));
    border: 1px solid rgba(255, 255, 255, 0.4);
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(10px);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
  }
  
  .message-item::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, #667eea, #764ba2);
    transform: scaleX(0);
    transition: transform 0.3s ease;
  }
  
  .message-item:hover::before {
    transform: scaleX(1);
  }
  
  .message-item:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
  }
  
  .message-item.user {
    margin-left: auto;
    max-width: 75%;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.1));
    border: 1px solid rgba(102, 126, 234, 0.3);
  }
  
  .message-item.ai {
    margin-right: auto;
    max-width: 85%;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(248, 250, 252, 0.8));
    border: 1px solid rgba(255, 255, 255, 0.5);
  }
  
  .message-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }
  
  .message-avatar {
    font-size: 20px;
    margin-right: 8px;
  }
  
  .message-info {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: 1;
  }
  
  .message-sender {
    font-weight: 600;
    color: #2c3e50;
    font-size: 14px;
  }
  
  .message-time {
    font-size: 12px;
    color: #6c757d;
  }
  
  .message-actions {
    display: flex;
    gap: 8px;
  }
  
  .action-btn {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 4px;
    padding: 4px 8px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 500;
    color: #495057;
    transition: all 0.3s ease;
  }
  
  .action-btn:hover {
    background: #e9ecef;
    border-color: #adb5bd;
  }
  
  .message-content {
    line-height: 1.5;
    color: #212529;
  }
  
  .message-text {
    margin-bottom: 8px;
  }
  
  /* 正在输入指示器 */
  .typing-indicator {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px;
    background: white;
    border-radius: 12px;
    margin-right: auto;
    max-width: 120px;
    border: 1px solid #e9ecef;
  }
  
  .typing-dots {
    display: flex;
    gap: 4px;
  }
  
  .typing-dots .dot {
    width: 8px;
    height: 8px;
    background: #007bff;
    border-radius: 50%;
    animation: typingDot 1.4s ease-in-out infinite both;
  }
  
  .typing-dots .dot:nth-child(1) { animation-delay: -0.32s; }
  .typing-dots .dot:nth-child(2) { animation-delay: -0.16s; }
  .typing-dots .dot:nth-child(3) { animation-delay: 0s; }
  
  @keyframes typingDot {
    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
  }
  
  /* 输入区域 */
  .chat-input-area {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background: white;
    border-top: 1px solid #e9ecef;
    padding: 15px 20px;
  }
  
  .input-container {
    position: relative;
  }
  
  .input-toolbar {
    display: flex;
    gap: 8px;
    margin-bottom: 12px;
  }
  
  .toolbar-btn {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    padding: 8px;
    cursor: pointer;
    font-size: 16px;
    transition: all 0.3s ease;
  }
  
  .toolbar-btn:hover,
  .toolbar-btn.active {
    background: #e9ecef;
    border-color: #adb5bd;
  }
  
  .input-wrapper {
    display: flex;
    gap: 12px;
    align-items: flex-end;
  }
  
  .chat-input {
    flex: 1;
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 14px;
    background: white;
    color: #212529;
    transition: border-color 0.3s;
    resize: none;
    min-height: 44px;
    max-height: 120px;
  }
  
  .chat-input:focus {
    outline: none;
    border-color: #007bff;
    box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25);
  }
  
  .send-btn {
    padding: 10px 20px;
    background: #007bff;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    transition: background-color 0.3s;
    min-width: 60px;
  }
  
  .send-btn:hover:not(:disabled) {
    background: #0056b3;
  }
  
  .send-btn:disabled {
    background: #6c757d;
    cursor: not-allowed;
  }
  
  /* 提示词模板 */
  .prompt-templates {
    position: absolute;
    bottom: 100%;
    left: 0;
    right: 0;
    background: white;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    margin-bottom: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }
  
  .template-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    border-bottom: 1px solid #e9ecef;
    font-weight: 600;
    color: #495057;
    background: #f8f9fa;
  }
  
  .template-list {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 8px;
    padding: 12px;
  }
  
  .template-item {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    padding: 8px 12px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
    text-align: left;
  }
  
  .template-item:hover {
    background: #e9ecef;
    border-color: #adb5bd;
  }
  
  /* 设置容器样式 */
  .chat-settings {
    padding: 20px 25px;
    display: flex;
    gap: 30px;
  }
  
  .setting-item.crystal-card {
    flex: 1;
    padding: 20px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(248, 250, 252, 0.8));
    border-radius: 15px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.3);
    backdrop-filter: blur(10px);
  }
  
  .neon-label {
    display: block;
    font-weight: 600;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 16px;
    margin-bottom: 15px;
  }
  
  .stat-info.counter-animation {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
  }
  
  .counter-number {
    font-size: 24px;
    font-weight: 700;
    color: #667eea;
    animation: counterPulse 2s ease-in-out infinite;
  }
  
  @keyframes counterPulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
  }
  
  .counter-text {
    color: #6c757d;
    font-weight: 500;
  }
  
  .setting-btn.liquid-button {
    width: 100%;
    padding: 12px 16px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    border: none;
    border-radius: 12px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 10px;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    margin-bottom: 12px;
    position: relative;
    overflow: hidden;
  }
  
  .setting-btn.liquid-button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s;
  }
  
  .setting-btn.liquid-button:hover::before {
    left: 100%;
  }
  
  .setting-btn.liquid-button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
  }
  
  .setting-btn.liquid-button:last-child {
    margin-bottom: 0;
  }
  
  /* 图标动画效果 */
  .tornado {
    animation: tornado 2s ease-in-out infinite;
  }
  
  @keyframes tornado {
    0%, 100% { transform: rotate(0deg); }
    50% { transform: rotate(180deg); }
  }
  
  .gear-spin:hover {
    animation: gearSpin 1s linear infinite;
  }
  
  @keyframes gearSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  
  /* 彩虹边框头部 */
  .sidebar-header.rainbow-border {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 25px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    position: relative;
  }
  
  .glow-text {
    margin: 0;
    font-size: 18px;
    font-weight: 700;
    text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
  }
  
  .collapse-btn.morphing-btn {
    background: rgba(255, 255, 255, 0.2);
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    cursor: pointer;
    color: white;
    transition: all 0.3s ease;
    font-weight: 600;
  }
  
  .collapse-btn.morphing-btn:hover {
    background: rgba(255, 255, 255, 0.3);
    transform: scale(1.1);
  }
  
  .arrow-dance {
    animation: arrowDance 2s ease-in-out infinite;
  }
  
  @keyframes arrowDance {
    0%, 100% { transform: translateX(0); }
    50% { transform: translateX(5px); }
  }
  
  /* 炫酷空状态和加载状态 */
  .empty-state.floating-card,
  .loading.magical-loading {
    text-align: center;
    padding: 80px 40px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(248, 250, 252, 0.8));
    border-radius: 25px;
    backdrop-filter: blur(15px);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.3);
    margin: 50px auto;
    max-width: 400px;
    position: relative;
    overflow: hidden;
  }
  
  .empty-icon.breathing {
    font-size: 64px;
    display: block;
    margin-bottom: 24px;
    animation: breathing 3s ease-in-out infinite;
    filter: drop-shadow(0 0 20px rgba(102, 126, 234, 0.4));
  }
  
  @keyframes breathing {
    0%, 100% { transform: scale(1); opacity: 0.8; }
    50% { transform: scale(1.1); opacity: 1; }
  }
  
  .empty-text.wave-text,
  .loading-text.sparkle {
    font-size: 18px;
    font-weight: 600;
    margin: 0;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  
  .loading-icon.spinning-galaxy {
    font-size: 56px;
    display: block;
    margin-bottom: 24px;
    animation: galaxySpin 2s linear infinite;
    filter: drop-shadow(0 0 25px rgba(118, 75, 162, 0.5));
  }
  
  @keyframes galaxySpin {
    0% { transform: rotate(0deg) scale(1); }
    50% { transform: rotate(180deg) scale(1.1); }
    100% { transform: rotate(360deg) scale(1); }
  }
  
  .loading-text.sparkle {
    position: relative;
  }
  
  .loading-text.sparkle::after {
    content: '✨';
    position: absolute;
    right: -30px;
    top: 50%;
    transform: translateY(-50%);
    animation: sparkle 1.5s ease-in-out infinite;
  }
  
  @keyframes sparkle {
    0%, 100% { opacity: 0; transform: translateY(-50%) rotate(0deg); }
    50% { opacity: 1; transform: translateY(-50%) rotate(180deg); }
  }
  
  /* 响应式设计 */
  @media (max-width: 768px) {
    .dataset-view { 
      padding: 15px; 
    }
    
    .view-header { 
      flex-direction: column; 
      gap: 20px; 
      padding: 20px; 
    }
    
    .header-actions { 
      flex-direction: column; 
      width: 100%; 
      gap: 15px; 
    }
    
    .search-input { 
      width: 100%; 
    }
    
    .chat-container.glass-morphism { 
      min-height: 500px; 
    }
    
    .chat-messages { 
      max-height: 350px; 
    }
    
    .chat-settings { 
      flex-direction: column; 
      gap: 20px; 
      padding: 15px 20px; 
    }
    
    .setting-item.crystal-card { 
      padding: 15px; 
    }
    
    .sidebar-header.rainbow-border { 
      padding: 15px 20px; 
    }
    
    .glow-text { 
      font-size: 16px; 
    }
  }
  
  /* 模态框样式 */
  .modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
  }
  
  .modal {
    background: white;
    border-radius: 12px;
    max-width: 500px;
    width: 90%;
    max-height: 80vh;
    overflow-y: auto;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  }
  
  .modal-header {
    padding: 20px 25px;
    border-bottom: 1px solid #e9ecef;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 12px 12px 0 0;
  }
  
  .modal-header h4 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
  }
  
  .close-btn {
    background: none;
    border: none;
    font-size: 24px;
    cursor: pointer;
    color: white;
    padding: 0;
    width: 30px;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: background-color 0.3s;
  }
  
  .close-btn:hover {
    background: rgba(255, 255, 255, 0.2);
  }
  
  .modal-body {
    padding: 25px;
  }
  
  .form-group {
    margin-bottom: 20px;
  }
  
  .form-group label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600;
    color: #495057;
  }
  
  .form-group input,
  .form-group select,
  .form-group textarea {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 14px;
    transition: border-color 0.3s;
    box-sizing: border-box;
  }
  
  .form-group input:focus,
  .form-group select:focus,
  .form-group textarea:focus {
    outline: none;
    border-color: #007bff;
    box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25);
  }
  
  .range-input {
    padding: 0;
  }
  
  .range-value {
    margin-left: 10px;
    font-weight: 600;
    color: #495057;
  }
  
  .form-actions {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    margin-top: 25px;
    padding-top: 20px;
    border-top: 1px solid #e9ecef;
  }
  
  .btn-cancel,
  .btn-submit {
    padding: 10px 20px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    transition: background-color 0.3s;
  }
  
  .btn-cancel {
    background: #6c757d;
    color: white;
    border: none;
  }
  
  .btn-cancel:hover {
    background: #5a6268;
  }
  
  .btn-submit {
    background: #28a745;
    color: white;
    border: none;
  }
  
  .btn-submit:hover {
    background: #218838;
  }
  
  /* 文件上传特殊样式 */
  .upload-area {
    border: 2px dashed #dee2e6;
    border-radius: 8px;
    padding: 40px;
    text-align: center;
    background: #f8f9fa;
    transition: all 0.3s ease;
    margin-bottom: 20px;
  }
  
  .upload-area:hover {
    border-color: #007bff;
    background: #e3f2fd;
  }
  
  .upload-icon {
    font-size: 48px;
    margin-bottom: 16px;
    color: #6c757d;
  }
  
  .file-input {
    display: none;
  }
  
  .upload-btn {
    padding: 10px 20px;
    background: #007bff;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 500;
    margin-top: 12px;
    transition: background-color 0.3s;
  }
  
  .upload-btn:hover {
    background: #0056b3;
  }
  
  .uploaded-files {
    margin-top: 20px;
  }
  
  .file-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    background: #e9ecef;
    border-radius: 6px;
    margin-bottom: 8px;
  }
  
  .remove-file-btn {
    background: #dc3545;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
    cursor: pointer;
    font-size: 12px;
    transition: background-color 0.3s;
  }
  
  .remove-file-btn:hover {
    background: #c82333;
  }
  
  /* 响应式设计 */
  @media (max-width: 768px) {
    .dataset-view {
      padding: 15px;
    }
  
    .view-header {
      flex-direction: column;
      gap: 15px;
      text-align: center;
    }
  
    .header-actions {
      flex-direction: column;
      width: 100%;
    }
  
    .search-box {
      width: 100%;
    }
  
    .search-input {
      flex: 1;
    }
  
    .chat-container {
      flex-direction: column;
      min-height: auto;
    }
  
    .chat-sidebar {
      width: 100%;
      order: -1;
      max-height: 200px;
    }
  
    .chat-messages {
      max-height: 400px;
    }
  
    .sort-controls {
      flex-direction: column;
      align-items: stretch;
      gap: 10px;
    }
  
    .sort-controls select {
      width: 100%;
    }
  
    .modal {
      width: 95%;
      margin: 10px;
    }
  
    .form-actions {
      flex-direction: column;
      gap: 12px;
    }
  
    .btn-cancel,
    .btn-submit {
      width: 100%;
    }
  }
</style>
