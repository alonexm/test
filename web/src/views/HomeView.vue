<template>
  <div class="app-layout">
    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 顶部标题栏 -->
      <header class="content-header" v-if="current">
        <div class="header-content">
          <button class="back-btn" @click="current = null">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="m15 18-6-6 6-6" />
            </svg>
          </button>
          <h1 class="page-title">{{menuItems.find(item => item.title === current)?.description || '主页'}}</h1>
        </div>
      </header>

      <!-- 主页内容 -->
      <div class="content-body" v-if="!current">
        <div class="welcome-section">
          <div class="welcome-content">
            <h1 class="welcome-title">{{ topic }}</h1>
            <p class="welcome-subtitle">智能数据分析与机器学习平台</p>

            <!-- 功能卡片网格 -->
            <div class="feature-grid">
              <div class="feature-card" v-for="item in menuItems.slice(0, 4)" :key="item.title"
                @click="current = item.title">
                <div class="card-icon">{{ item.icon }}</div>
                <h3 class="card-title">{{ item.description }}</h3>
                <p class="card-description">点击开始使用</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 动态组件内容 -->
      <div class="component-wrapper" v-if="currentComponent">
        <component :is="currentComponent" />
      </div>

      <!-- 加载状态 -->
      <div v-if="current && !currentComponent" class="loading-container">
        <div class="loading-spinner"></div>
        <p class="loading-text">正在加载组件...</p>
      </div>
    </main>

    <!-- 悬浮底部导航栏 -->
    <nav class="floating-navbar">
      <div class="navbar-container">
        <!-- Logo区域 -->
        <div class="navbar-logo">
          <div class="logo-container">
            <img src="@/assets/logo.svg" alt="Logo" class="logo" />
          </div>
        </div>

        <!-- 导航菜单 -->
        <div class="navbar-menu">
          <div class="nav-item" v-for="item in menuItems" :key="item.title" :class="{ active: current === item.title }"
            @click="current = item.title" :title="item.description">
            <div class="nav-icon">{{ item.icon }}</div>
            <span class="nav-label">{{ item.description }}</span>
          </div>
        </div>

        <!-- 用户区域 -->
        <div class="navbar-user">
          <div class="user-section">
            <div class="user-avatar" :title="userStore.username || '管理员'">
              {{ userStore.username ? userStore.username.charAt(0).toUpperCase() : "A" }}
            </div>
            <div class="user-dropdown">
              <div class="dropdown-menu">
                <button class="dropdown-item" @click="goToAdmin">
                  <span class="item-icon">⚙️</span>
                  后台管理
                </button>
                <button class="dropdown-item logout" @click="handleLogout">
                  <span class="item-icon">🚪</span>
                  退出登录
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </nav>
  </div>
</template>

<script setup>
import { ref, computed, shallowRef, onMounted, watch, markRaw, nextTick } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";

const topic = '工业互联网日志异常解析的 RAG辅助分析平台';
// 存储已加载的组件 - 使用shallowRef避免组件被深度响应式化
const loadedComponents = shallowRef({});

const menu = [
  { title: 'analysis', description: '异常检测', icon: '📊' }
];

const functions = [
];

const page = [
  { title: 'chat', description: '知识问答', icon: '🤖' }
];

// 使用Vite的glob导入功能预加载所有Home组件
const homeComponents = import.meta.glob('@/views/Home*View.vue', { eager: false });

// 使用Vite的glob导入功能预加载所有Page组件
const pageComponents = import.meta.glob('@/views/Page*View.vue', { eager: false });

const userStore = useUserStore();

// 合并 menu 和 functions 数组
const menuItems = computed(() => {
  const allItems = [...menu, ...functions, ...page];
  // 根据用户权限过滤菜单项
  return allItems.filter(item => userStore.userPermissions.includes(item.title));
});

// 将下划线命名转换为驼峰命名
const toCamelCase = (text) => {
  if (!text) return "";
  return text.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join('');
};

// 根据title生成组件路径键
const generateComponentKey = (title) => {
  // 处理下划线命名，转换为驼峰命名
  const camelCaseTitle = toCamelCase(title);
  const componentName = 'Home' + camelCaseTitle + 'View';
  return `/src/views/${componentName}.vue`;
};

// 动态加载组件 - 简化版本
const loadComponent = async (componentName) => {
  try {
    const componentKey = generateComponentKey(componentName);
    const camelCaseTitle = toCamelCase(componentName);

    // 尝试多种可能的路径格式（包括下划线命名和驼峰命名）
    const possibleKeys = [
      componentKey,
      `@/views/Home${camelCaseTitle}View.vue`,
      `/src/views/Home${camelCaseTitle}View.vue`,
      // 保留原有的简单首字母大写方式（向后兼容）
      `@/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`,
      `/src/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`
    ];

    for (const key of possibleKeys) {
      if (homeComponents[key]) {
        const module = await homeComponents[key]();
        loadedComponents.value[componentName] = markRaw(module.default);
        return module.default;
      }
    }

    for (const key of possibleKeys) {
      if (pageComponents[key]) {
        const module = await pageComponents[key]();
        loadedComponents.value[componentName] = markRaw(module.default);
        return module.default;
      }
    }

    console.error(`未找到组件: ${componentName}`);
    return null;
  } catch (error) {
    console.error(`加载组件失败 ${componentName}:`, error);
    return null;
  }
};

// 获取当前选中项对应的组件
const currentComponent = computed(() => {
  return loadedComponents.value[current.value];
});

// 动态设置current为第一个menuItems的title
const current = ref("");
const router = useRouter();

// 监听current变化，动态加载组件
watch(current, async (newValue, oldValue) => {
  if (!loadedComponents.value[newValue]) {
    const component = await loadComponent(newValue);
    if (component) {
      // 强制触发响应式更新
      loadedComponents.value = { ...loadedComponents.value };
    }
  }
});

// 组件挂载后初始化
onMounted(async () => {
  // 获取所有可用的菜单项
  const allItems = [...menu, ...functions, ...page];
  const availableTitles = allItems.map(item => item.title);
  
  // 如果权限为空，或者权限不包含所有可用的项，则更新权限
  // 这样可以确保functions等新添加的项能够显示
  if (userStore.userPermissions.length === 0 || 
      !availableTitles.every(title => userStore.userPermissions.includes(title))) {
    userStore.setUserPermissions(availableTitles);
  }

  // 等待menuItems更新后，设置current为第一个menuItems的title
  // 使用nextTick确保computed属性已更新
  await nextTick();
  
  if (menuItems.value.length > 0) {
    if (!current.value) {
      current.value = menuItems.value[0].title;
    }
    
    // 加载对应的组件
    await loadComponent(current.value);
    // 强制触发响应式更新
    loadedComponents.value = { ...loadedComponents.value };
  }
});



const handleLogout = () => {
  userStore.logout();
  router.push('/login');
};

const goToAdmin = () => {
  router.push('/admin');
};
</script>

<style scoped>

/* 主布局 */
.app-layout {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #0f1419 0%, #1a202c 25%, #2d3748 50%, #4a5568 75%, #2d3748 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  color: #ffffff;
  animation: backgroundShift 10s ease-in-out infinite;
}

@keyframes backgroundShift {
  0%, 100% { background: linear-gradient(135deg, #0f1419 0%, #1a202c 25%, #2d3748 50%, #4a5568 75%, #2d3748 100%); }
  50% { background: linear-gradient(135deg, #2d3748 0%, #4a5568 25%, #1a202c 50%, #0f1419 75%, #1a202c 100%); }
}

/* 主内容区域 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  margin-bottom: 120px; /* 为底部导航栏留出更多空间 */
}

.main-content::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 20% 80%, rgba(66, 153, 225, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(128, 90, 213, 0.08) 0%, transparent 50%);
  pointer-events: none;
  z-index: 1;
}

/* 内容头部 */
.content-header {
  padding: 20px 24px;
  border-bottom: 2px solid rgba(66, 153, 225, 0.2);
  background: linear-gradient(90deg, rgba(45, 55, 72, 0.9), rgba(74, 85, 104, 0.9));
  backdrop-filter: blur(10px);
  position: relative;
  z-index: 10;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.back-btn {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #4299e1, #63b3ed);
  border: 2px solid rgba(255, 255, 255, 0.8);
  border-radius: 50%;
  color: #ffffff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 0 15px rgba(66, 153, 225, 0.4);
}

.back-btn:hover {
  transform: scale(1.1) rotate(-10deg);
  box-shadow: 0 0 25px rgba(66, 153, 225, 0.6);
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin: 0;
  color: #ffffff;
  text-shadow: 
    0 0 10px rgba(66, 153, 225, 0.6),
    0 0 20px rgba(99, 179, 237, 0.4);
  background: linear-gradient(45deg, #4299e1, #63b3ed, #90cdf4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 内容主体 */
.content-body {
  flex: 1;
  overflow-y: auto;
  padding: 40px 24px;
  padding-bottom: 60px; /* 为底部导航栏留出额外空间 */
  position: relative;
  z-index: 10;
}

.welcome-section {
  max-width: 1200px;
  margin: 0 auto;
  text-align: center;
}

.welcome-content {
  margin-bottom: 60px;
}

.welcome-title {
  font-size: 3rem;
  font-weight: 800;
  margin-bottom: 16px;
  background: linear-gradient(45deg, #4299e1, #63b3ed, #90cdf4, #805ad5, #9f7aea);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 30px rgba(66, 153, 225, 0.3);
  animation: titleGlow 4s ease-in-out infinite;
}

@keyframes titleGlow {
  0%, 100% { 
    filter: drop-shadow(0 0 10px rgba(66, 153, 225, 0.4));
  }
  50% { 
    filter: drop-shadow(0 0 20px rgba(66, 153, 225, 0.6)) drop-shadow(0 0 30px rgba(99, 179, 237, 0.4));
  }
}

.welcome-subtitle {
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 40px;
  text-shadow: 0 0 5px rgba(255, 255, 255, 0.3);
}

/* 功能卡片网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 30px;
  max-width: 800px;
  margin: 0 auto;
}

.feature-card {
  background: linear-gradient(135deg, rgba(45, 55, 72, 0.8), rgba(74, 85, 104, 0.8));
  border: 2px solid;
  border-image: linear-gradient(45deg, #4299e1, #63b3ed, #90cdf4) 1;
  border-radius: 20px;
  padding: 32px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
  box-shadow: 
    0 10px 30px rgba(0, 0, 0, 0.2),
    0 0 20px rgba(66, 153, 225, 0.1);
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(66, 153, 225, 0.2), transparent);
  transition: left 0.8s ease;
}

.feature-card:hover::before {
  left: 100%;
}

.feature-card::after {
  content: '';
  position: absolute;
  top: -2px;
  left: -2px;
  right: -2px;
  bottom: -2px;
  background: linear-gradient(45deg, #4299e1, #63b3ed, #90cdf4, #805ad5);
  border-radius: 20px;
  z-index: -1;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.feature-card:hover::after {
  opacity: 1;
}

.feature-card:hover {
  transform: translateY(-10px) scale(1.02);
  box-shadow: 
    0 20px 60px rgba(0, 0, 0, 0.3),
    0 0 40px rgba(66, 153, 225, 0.4),
    0 0 80px rgba(99, 179, 237, 0.2);
}

.card-icon {
  font-size: 3rem;
  margin-bottom: 16px;
  transition: all 0.3s ease;
  filter: drop-shadow(0 0 10px rgba(66, 153, 225, 0.4));
}

.feature-card:hover .card-icon {
  transform: scale(1.2) rotate(10deg);
  filter: drop-shadow(0 0 20px rgba(66, 153, 225, 0.6));
}

.card-title {
  font-size: 1.25rem;
  font-weight: 700;
  margin-bottom: 8px;
  color: #ffffff;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}

.card-description {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.8);
  margin: 0;
  text-shadow: 0 0 5px rgba(255, 255, 255, 0.2);
}

/* 组件包装器 */
.component-wrapper {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 24px;
  padding-bottom: 40px; /* 额外的底部内边距 */
  position: relative;
  z-index: 10;
}

/* 加载状态 */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  gap: 16px;
  position: relative;
  z-index: 10;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.1);
  border-top: 4px solid #4299e1;
  border-right: 4px solid #63b3ed;
  border-bottom: 4px solid #90cdf4;
  border-left: 4px solid #805ad5;
  border-radius: 50%;
  animation: elegantSpin 2s linear infinite;
  box-shadow: 
    0 0 20px rgba(66, 153, 225, 0.4),
    0 0 40px rgba(99, 179, 237, 0.2);
}

@keyframes elegantSpin {
  0% { 
    transform: rotate(0deg);
    filter: hue-rotate(0deg);
  }
  100% { 
    transform: rotate(360deg);
    filter: hue-rotate(45deg);
  }
}

.loading-text {
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  text-shadow: 0 0 10px rgba(66, 153, 225, 0.6);
  animation: textPulse 2s ease-in-out infinite;
}

@keyframes textPulse {
  0%, 100% { opacity: 0.8; }
  50% { opacity: 1; }
}

/* 悬浮底部导航栏 */
.floating-navbar {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: calc(100% - 40px);
  max-width: 1200px;
  background: rgba(31, 41, 55, 0.85);
  border: 1px solid rgba(75, 85, 99, 0.4);
  border-radius: 0;
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 15px 25px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.6),
    0 4px 16px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
  z-index: 999;
  backdrop-filter: blur(20px) saturate(180%);
  transition: all 0.3s ease;
}

.floating-navbar::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent 0%, rgba(255, 255, 255, 0.05) 50%, transparent 100%);
  animation: navShimmer 6s infinite;
  pointer-events: none;
}

@keyframes navShimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.floating-navbar:hover {
  transform: translateX(-50%) translateY(-2px);
  background: rgba(31, 41, 55, 0.9);
  border-color: rgba(107, 114, 128, 0.6);
  box-shadow: 
    0 12px 40px rgba(0, 0, 0, 0.7),
    0 6px 20px rgba(0, 0, 0, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.15);
}

.navbar-container {
  display: flex;
  justify-content: space-around;
  align-items: center;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
}

.navbar-logo {
  flex: 0 0 60px; /* Fixed width for logo */
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-container {
  width: 40px;
  height: 40px;
  background: rgba(75, 85, 99, 0.8);
  border: 1px solid rgba(107, 114, 128, 0.6);
  border-radius: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 
    0 2px 8px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.logo-container:hover {
  background: rgba(107, 114, 128, 0.9);
  border-color: rgba(156, 163, 175, 0.8);
  box-shadow: 
    0 4px 12px rgba(0, 0, 0, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.15);
}

.logo {
  width: 24px;
  height: 24px;
  filter: brightness(0) invert(1);
}

.navbar-menu {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
}

.nav-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 12px 16px;
  border-radius: 0;
  cursor: pointer;
  transition: all 0.3s ease;
  overflow: hidden;
  border: 1px solid transparent;
  min-width: 70px;
  height: 60px;
}

.nav-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  transition: left 0.5s ease;
}

.nav-item:hover::before {
  left: 100%;
}

.nav-item:hover {
  background: rgba(75, 85, 99, 0.6);
  border-color: rgba(107, 114, 128, 0.8);
  transform: translateY(-2px);
  box-shadow: 
    0 4px 16px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.nav-item.active {
  background: rgba(107, 114, 128, 0.8);
  color: #ffffff;
  border-color: rgba(156, 163, 175, 0.9);
  transform: translateY(-2px);
  box-shadow: 
    0 6px 20px rgba(0, 0, 0, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.15);
}

.nav-item.active .nav-icon {
  transform: scale(1.2) rotate(10deg);
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.8);
}

.nav-icon {
  min-width: 24px;
  height: 24px;
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.nav-label {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
  opacity: 0.8;
  transition: all 0.3s ease;
  text-shadow: 0 0 5px rgba(255, 255, 255, 0.3);
  text-align: center;
}

.nav-item:hover .nav-label,
.nav-item.active .nav-label {
  opacity: 1;
  transform: scale(1.1);
}

.navbar-user {
  flex: 0 0 60px; /* Fixed width for user section */
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-section {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar {
  width: 40px;
  height: 40px;
  background: rgba(75, 85, 99, 0.8);
  border: 1px solid rgba(107, 114, 128, 0.6);
  border-radius: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #ffffff;
  box-shadow: 
    0 2px 8px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.user-avatar:hover {
  background: rgba(107, 114, 128, 0.9);
  border-color: rgba(156, 163, 175, 0.8);
  transform: translateY(-2px);
  box-shadow: 
    0 4px 12px rgba(0, 0, 0, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.15);
}

.user-dropdown {
  position: absolute;
  bottom: 100%;
  right: 0;
  margin-bottom: 15px;
}

.dropdown-menu {
  background: rgba(31, 41, 55, 0.95);
  border: 1px solid rgba(75, 85, 99, 0.6);
  border-radius: 0;
  min-width: 160px;
  opacity: 0;
  visibility: hidden;
  transform: translateY(10px);
  transition: all 0.3s ease;
  z-index: 1000;
  backdrop-filter: blur(20px) saturate(180%);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.6),
    0 4px 16px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.user-section:hover .dropdown-menu {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.dropdown-item {
  width: 100%;
  padding: 12px 16px;
  border: none;
  background: transparent;
  color: #ffffff;
  text-align: left;
  cursor: pointer;
  display: flex;
  align-items: center;
  transition: all 0.2s ease;
  font-size: 14px;
  font-weight: 500;
}

.dropdown-item:hover {
  background: rgba(75, 85, 99, 0.6);
  color: #ffffff;
}

.dropdown-item.logout:hover {
  background: rgba(127, 29, 29, 0.6);
  color: #fca5a5;
}

.item-icon {
  margin-right: 8px;
  font-size: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .main-content {
    margin-bottom: 140px; /* 移动端导航栏高度更大 */
  }

  .floating-navbar {
    width: calc(100% - 20px);
    bottom: 10px;
    padding: 12px 20px;
  }

  .navbar-container {
    gap: 15px;
  }

  .navbar-logo, .navbar-user {
    flex: 0 0 50px;
  }

  .navbar-menu {
    gap: 15px;
  }

  .nav-item {
    min-width: 60px;
    height: 55px;
    padding: 10px 12px;
  }

  .nav-icon {
    font-size: 18px;
  }

  .nav-label {
    font-size: 11px;
  }
  
  .welcome-title {
    font-size: 2rem;
  }
  
  .feature-grid {
    grid-template-columns: 1fr;
    max-width: 400px;
  }
  
  .content-body {
    padding: 20px 16px;
    padding-bottom: 80px; /* 移动端额外空间 */
  }
  
  .component-wrapper {
    padding: 16px;
    padding-bottom: 60px; /* 移动端额外空间 */
  }
}

@media (max-width: 480px) {
  .main-content {
    margin-bottom: 160px;
  }

  .floating-navbar {
    width: calc(100% - 10px);
    bottom: 5px;
    padding: 10px 15px;
  }

  .navbar-container {
    gap: 10px;
  }

  .navbar-logo, .navbar-user {
    flex: 0 0 45px;
  }

  .logo-container, .user-avatar {
    width: 35px;
    height: 35px;
    border-radius: 0;
  }

  .navbar-menu {
    gap: 8px;
  }

  .nav-item {
    min-width: 50px;
    height: 50px;
    padding: 8px 10px;
  }

  .nav-icon {
    font-size: 16px;
  }

  .nav-label {
    font-size: 10px;
    margin-top: 2px;
  }
  
  .welcome-title {
    font-size: 1.5rem;
  }
  
  .page-title {
    font-size: 20px;
  }

  .user-dropdown {
    right: -20px;
  }

  .dropdown-menu {
    min-width: 140px;
  }
}

</style>