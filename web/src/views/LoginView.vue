<template>
  <div class="page-container">
    <!-- 末日暗黑背景 -->
    <div class="apocalypse-background">
      <div class="darkness-layer layer-1"></div>
      <div class="darkness-layer layer-2"></div>
      <div class="darkness-layer layer-3"></div>
      <div class="smoke-effect smoke-1"></div>
      <div class="smoke-effect smoke-2"></div>
      <div class="smoke-effect smoke-3"></div>
    </div>

    <!-- 废墟裂纹效果 -->
    <div class="crack-overlay">
      <div class="crack crack-1"></div>
      <div class="crack crack-2"></div>
      <div class="crack crack-3"></div>
    </div>

    <!-- 灾难警报效果 -->
    <div class="alert-flashes">
      <div class="flash-light flash-left"></div>
      <div class="flash-light flash-right"></div>
    </div>

    <!-- 废墟碎片 -->
    <div class="debris-particles">
      <div class="debris debris-1"></div>
      <div class="debris debris-2"></div>
      <div class="debris debris-3"></div>
      <div class="debris debris-4"></div>
    </div>

    <!-- 危险扫描线 -->
    <div class="danger-scan-lines">
      <div class="danger-scan"></div>
    </div>

    <!-- 登录面板 -->
    <div class="login-panel" :class="{ 'register-mode': !isLogin }">
      <!-- 危险边角 -->
      <div class="danger-corner top-left"></div>
      <div class="danger-corner top-right"></div>
      <div class="danger-corner bottom-left"></div>
      <div class="danger-corner bottom-right"></div>

      <!-- 警示框架 -->
      <div class="warning-frame">
        <div class="frame-edge edge-tl"></div>
        <div class="frame-edge edge-tr"></div>
        <div class="frame-edge edge-bl"></div>
        <div class="frame-edge edge-br"></div>
      </div>

      <!-- 标题区 -->
      <div class="title-section">
        <div class="title-main">
          <span class="title-cn">{{ isLogin ? '身份验证' : '注册入驻' }}</span>
          <span class="title-divider">⚠</span>
          <span class="title-en">{{ isLogin ? 'IDENTITY VERIFY' : 'REGISTER' }}</span>
        </div>
        <div class="title-subtitle">AI智能识别系统</div>
      </div>

      <!-- 表单内容 -->
      <form @submit.prevent="isLogin ? handleLogin() : handleRegister()" class="form-content">
        <!-- 用户名 -->
        <div class="form-field">
          <div class="field-label">
            <span class="label-cn">用户名</span>
            <span class="label-en">USERNAME</span>
          </div>
          <div class="field-input">
            <input v-model="username" type="text" placeholder="请输入用户名" required />
            <div class="input-glow"></div>
          </div>
        </div>

        <!-- 邮箱 -->
        <div class="form-field" v-if="!isLogin">
          <div class="field-label">
            <span class="label-cn">电子邮箱</span>
            <span class="label-en">EMAIL</span>
          </div>
          <div class="field-input">
            <input v-model="email" type="email" placeholder="请输入邮箱地址" required />
            <div class="input-glow"></div>
          </div>
        </div>

        <!-- 手机 -->
        <div class="form-field" v-if="!isLogin">
          <div class="field-label">
            <span class="label-cn">联系电话</span>
            <span class="label-en">PHONE</span>
          </div>
          <div class="field-input">
            <input v-model="phone" type="text" placeholder="请输入手机号码" required />
            <div class="input-glow"></div>
          </div>
        </div>

        <!-- 密码 -->
        <div class="form-field">
          <div class="field-label">
            <span class="label-cn">密码</span>
            <span class="label-en">PASSWORD</span>
          </div>
          <div class="field-input">
            <input v-model="password" type="password" placeholder="请输入密码" required />
            <div class="input-glow"></div>
          </div>
        </div>

        <!-- 角色选择 -->
        <div class="form-field" v-if="!isLogin">
          <div class="field-label">
            <span class="label-cn">权限等级</span>
            <span class="label-en">AUTHORIZATION</span>
          </div>
          <div class="role-selector">
            <div v-for="role in roles" :key="role.role" :class="['role-card', { 'active': selectedRole === role.role }]"
              @click="selectedRole = role.role">
              <div class="role-icon">{{ role.role === 'admin' ? '⚠' : '◆' }}</div>
              <div class="role-name">{{ role.display_name }}</div>
            </div>
          </div>
        </div>

        <!-- 记住我 -->
        <div class="form-field inline" v-if="isLogin">
          <label class="checkbox-wrapper">
            <input type="checkbox" v-model="rememberMe" />
            <span class="checkbox-mark"></span>
            <span class="checkbox-text">记住登录状态</span>
          </label>
        </div>

        <!-- 消息提示 -->
        <div v-if="errorMessage" class="message-alert error">
          <span class="alert-icon">⚠</span>
          <span class="alert-text">{{ errorMessage }}</span>
        </div>
        <div v-if="successMessage" class="message-alert success">
          <span class="alert-icon">✓</span>
          <span class="alert-text">{{ successMessage }}</span>
        </div>

        <!-- 提交按钮 -->
        <button type="submit" class="submit-button">
          <span class="btn-pulse"></span>
          <span class="btn-text-cn">{{ isLogin ? '登 录' : '注 册' }}</span>
          <span class="btn-text-en">{{ isLogin ? 'LOGIN' : 'REGISTER' }}</span>
          <div class="btn-danger-scan"></div>
        </button>
      </form>

      <!-- 危险标识 -->
      <div class="danger-badge">
        <div class="badge-icon">⚠</div>
        <div class="badge-text">{{ isLogin ? '验证' : '注册' }}</div>
      </div>
    </div>

    <!-- 底部切换 -->
    <div class="switch-mode">
      <button @click="toggleForm" class="switch-btn">
        <span class="switch-text">{{ isLogin ? '还没有账号？立即注册' : '已有账号？返回登录' }}</span>
        <div class="switch-glow"></div>
      </button>
    </div>

    <!-- 系统标识 -->
    <div class="system-badge">
      <div class="badge-icon">▲</div>
      <div class="badge-text">
        <div class="badge-cn">人工智能识别系统</div>
        <div class="badge-en">AI RECOGNITION SYSTEM</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";
import http from "@/utils/http";

const username = ref("");
const password = ref("");
const email = ref("");
const phone = ref("");
const rememberMe = ref(false);
const isLogin = ref(true);
const errorMessage = ref("");
const successMessage = ref("");
const router = useRouter();
const userStore = useUserStore();

const roles = [
  { role: 'admin', display_name: '管理员', allow: ['analysis', 'pet', 'document_management', 'chat', 'panel', 'users', 'history', 'center', 'setting', 'log'] },
  { role: 'user', display_name: '用户', allow: ['analysis', 'pet', 'document_management', 'users', 'history', 'center', 'chat', 'panel', 'setting'] }
];
const selectedRole = ref(roles[0].role);

onMounted(() => {
  const sessionId = localStorage.getItem("sessionId");
  if (sessionId) {
    router.push("/home");
    return;
  }
  const savedCredentials = localStorage.getItem("userCredentials");
  if (savedCredentials) {
    const credentials = JSON.parse(savedCredentials);
    username.value = credentials.username;
    password.value = credentials.password;
    rememberMe.value = true;
  }
});

function toggleForm() {
  isLogin.value = !isLogin.value;
  errorMessage.value = "";
  successMessage.value = "";
}

async function handleRegister() {
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/users/', {
      username: username.value,
      email: email.value,
      password: password.value,
      phone: phone.value,
      role: selectedRole.value
    });
    const data = response.data;
    if (data.code === 200) {
      successMessage.value = data.message || "注册成功，请登录";
      setTimeout(() => {
        isLogin.value = true;
        successMessage.value = "";
      }, 3000);
    } else {
      errorMessage.value = data.message || "注册失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.message || '注册过程中发生错误';
  }
}

async function handleLogin() {
  console.log(username.value, password.value);
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/users/login/', {
      username: username.value,
      password: password.value
    });
    const data = response.data;
    if (data.code === 200) {
      const userData = data.data;
      const roleConfig = roles.find(role => role.role === userData.role);
      const userPermissions = roleConfig ? roleConfig.allow : [];

      localStorage.setItem("userId", userData.user_id);
      localStorage.setItem("username", userData.username);
      localStorage.setItem("userRole", userData.role);
      localStorage.setItem("userPermissions", JSON.stringify(userPermissions));

      const sessionId = Date.now().toString();
      localStorage.setItem("sessionId", sessionId);

      userStore.setUsername(userData.username);
      userStore.setUserId(userData.user_id);
      userStore.setUserRole(userData.role);
      userStore.setUserPermissions(userPermissions);

      if (rememberMe.value) {
        const credentials = {
          username: username.value,
          password: password.value
        };
        localStorage.setItem("userCredentials", JSON.stringify(credentials));
      } else {
        localStorage.removeItem("userCredentials");
      }

      router.push("/home");
    } else {
      errorMessage.value = data.message || "登录失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.message || '登录过程中发生错误';
  }
}
</script>


<style scoped>

@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;600;700;900&family=Orbitron:wght@400;500;700;900&display=swap');

/* ==================== 全局容器 - 末日风格 ==================== */
.page-container {
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background:
    linear-gradient(135deg, #000000 0%, #0d0000 20%, #1a0000 40%, #0d0000 60%, #000000 100%);
  padding: 40px 20px;
  gap: 30px;
  position: relative;
  overflow: hidden;
  font-family: 'Noto Sans SC', sans-serif;
}

.page-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image:
    repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(139, 0, 0, 0.03) 2px, rgba(139, 0, 0, 0.03) 4px),
    repeating-linear-gradient(90deg, transparent, transparent 2px, rgba(139, 0, 0, 0.03) 2px, rgba(139, 0, 0, 0.03) 4px);
  pointer-events: none;
  animation: grid-pulse 3s ease-in-out infinite;
}

@keyframes grid-pulse {

  0%,
  100% {
    opacity: 0.3;
  }

  50% {
    opacity: 0.6;
  }
}

/* 末日暗黑背景 */
.apocalypse-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  opacity: 0.8;
  z-index: 0;
}

.darkness-layer {
  position: absolute;
  background: radial-gradient(ellipse, rgba(139, 0, 0, 0.4) 0%, rgba(75, 0, 0, 0.25) 30%, rgba(50, 0, 0, 0.1) 50%, transparent 70%);
  filter: blur(120px);
  animation: darkness-drift 25s ease-in-out infinite;
  border-radius: 50%;
}

.layer-1 {
  width: 1200px;
  height: 1200px;
  top: -400px;
  left: -300px;
  animation-delay: 0s;
}

.layer-2 {
  width: 1400px;
  height: 1400px;
  bottom: -500px;
  right: -400px;
  animation-delay: 8s;
}

.layer-3 {
  width: 1000px;
  height: 1000px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: 16s;
}

@keyframes darkness-drift {

  0%,
  100% {
    transform: translate(0, 0) scale(1) rotate(0deg);
    opacity: 0.8;
  }

  33% {
    transform: translate(50px, -50px) scale(1.15) rotate(3deg);
    opacity: 1;
  }

  66% {
    transform: translate(-30px, 40px) scale(0.9) rotate(-2deg);
    opacity: 0.7;
  }
}

/* 烟雾效果 */
.smoke-effect {
  position: absolute;
  width: 350px;
  height: 350px;
  opacity: 0.3;
  filter: blur(60px);
  background: radial-gradient(ellipse, rgba(100, 0, 0, 0.5) 0%, rgba(60, 0, 0, 0.3) 40%, transparent 70%);
  animation: smoke-float 20s ease-in-out infinite;
}

.smoke-1 {
  top: 10%;
  right: 15%;
  animation-delay: 0s;
}

.smoke-2 {
  bottom: 20%;
  left: 10%;
  animation-delay: 7s;
}

.smoke-3 {
  top: 60%;
  right: 20%;
  animation-delay: 14s;
}

@keyframes smoke-float {

  0%,
  100% {
    transform: translate(0, 0) scale(1);
    opacity: 0.25;
  }

  50% {
    transform: translate(30px, -40px) scale(1.3);
    opacity: 0.4;
  }
}

/* 废墟裂纹效果 */
.crack-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
  opacity: 0.15;
}

.crack {
  position: absolute;
  background: linear-gradient(90deg, transparent, rgba(139, 0, 0, 0.6), transparent);
  box-shadow: 0 0 10px rgba(139, 0, 0, 0.5);
}

.crack-1 {
  width: 2px;
  height: 40%;
  top: 10%;
  left: 25%;
  transform: rotate(15deg);
  animation: crack-glow 4s ease-in-out infinite;
}

.crack-2 {
  width: 3px;
  height: 55%;
  top: 30%;
  right: 30%;
  transform: rotate(-20deg);
  animation: crack-glow 4s ease-in-out infinite 1.5s;
}

.crack-3 {
  width: 2px;
  height: 35%;
  bottom: 15%;
  left: 60%;
  transform: rotate(25deg);
  animation: crack-glow 4s ease-in-out infinite 3s;
}

@keyframes crack-glow {

  0%,
  100% {
    opacity: 0.3;
    box-shadow: 0 0 10px rgba(139, 0, 0, 0.5);
  }

  50% {
    opacity: 0.7;
    box-shadow: 0 0 20px rgba(220, 20, 60, 0.8);
  }
}

/* 灾难警报闪烁 */
.alert-flashes {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
}

.flash-light {
  position: absolute;
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(220, 20, 60, 0.4) 0%, transparent 70%);
  filter: blur(80px);
  animation: alert-flash 3s ease-in-out infinite;
}

.flash-left {
  top: 20%;
  left: 5%;
  animation-delay: 0s;
}

.flash-right {
  top: 60%;
  right: 8%;
  animation-delay: 1.5s;
}

@keyframes alert-flash {

  0%,
  100% {
    opacity: 0;
    transform: scale(0.8);
  }

  10%,
  30% {
    opacity: 0.8;
    transform: scale(1.2);
  }

  20%,
  40% {
    opacity: 0;
    transform: scale(1);
  }
}

/* 废墟碎片 */
.debris-particles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

.debris {
  position: absolute;
  width: 6px;
  height: 6px;
  background: rgba(139, 0, 0, 0.6);
  box-shadow: 0 0 15px rgba(220, 20, 60, 0.8);
  animation: debris-fall 15s linear infinite;
}

.debris-1 {
  left: 15%;
  animation-delay: 0s;
}

.debris-2 {
  left: 45%;
  animation-delay: 5s;
}

.debris-3 {
  left: 70%;
  animation-delay: 10s;
}

.debris-4 {
  left: 85%;
  animation-delay: 2.5s;
}

@keyframes debris-fall {
  0% {
    top: -10%;
    opacity: 0;
  }

  10% {
    opacity: 1;
  }

  90% {
    opacity: 1;
  }

  100% {
    top: 110%;
    opacity: 0;
  }
}

/* 危险扫描线 */
.danger-scan-lines {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 5;
}

.danger-scan {
  position: absolute;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, transparent, rgba(220, 20, 60, 0.8), rgba(255, 0, 0, 0.6), rgba(220, 20, 60, 0.8), transparent);
  box-shadow: 0 0 20px rgba(220, 20, 60, 1), 0 0 40px rgba(255, 0, 0, 0.5);
  animation: danger-scan-move 5s linear infinite;
}

@keyframes danger-scan-move {
  0% {
    top: 0;
    opacity: 0;
  }

  10% {
    opacity: 1;
  }

  90% {
    opacity: 1;
  }

  100% {
    top: 100%;
    opacity: 0;
  }
}

/* ==================== 登录面板 - 末日金属质感 ==================== */
.login-panel {
  position: relative;
  width: 520px;
  max-width: 95%;
  background: linear-gradient(135deg, rgba(20, 0, 0, 0.95) 0%, rgba(30, 5, 5, 0.98) 100%);
  backdrop-filter: blur(30px) saturate(200%);
  border: 3px solid rgba(220, 20, 60, 0.4);
  box-shadow:
    0 40px 100px rgba(0, 0, 0, 0.9),
    0 15px 40px rgba(139, 0, 0, 0.5),
    inset 0 2px 0 rgba(220, 20, 60, 0.2),
    inset 0 -2px 0 rgba(0, 0, 0, 0.8);
  padding: 55px 45px;
  z-index: 10;
  transition: all 0.4s ease;
}

.login-panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 6px;
  background: linear-gradient(90deg, transparent, rgba(220, 20, 60, 1), rgba(255, 0, 0, 0.8), rgba(220, 20, 60, 1), transparent);
  box-shadow: 0 0 25px rgba(220, 20, 60, 0.8);
  animation: panel-top-glow 3s ease-in-out infinite;
}

@keyframes panel-top-glow {

  0%,
  100% {
    opacity: 0.6;
  }

  50% {
    opacity: 1;
  }
}

.login-panel::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(139, 0, 0, 0.6), transparent);
}

/* 危险边角 */
.danger-corner {
  position: absolute;
  width: 40px;
  height: 40px;
  border: 3px solid #dc143c;
  opacity: 0.8;
  animation: corner-pulse 2s ease-in-out infinite;
}

.danger-corner.top-left {
  top: 15px;
  left: 15px;
  border-right: none;
  border-bottom: none;
}

.danger-corner.top-right {
  top: 15px;
  right: 15px;
  border-left: none;
  border-bottom: none;
}

.danger-corner.bottom-left {
  bottom: 15px;
  left: 15px;
  border-right: none;
  border-top: none;
}

.danger-corner.bottom-right {
  bottom: 15px;
  right: 15px;
  border-left: none;
  border-top: none;
}

@keyframes corner-pulse {

  0%,
  100% {
    opacity: 0.6;
    box-shadow: 0 0 10px rgba(220, 20, 60, 0.4);
  }

  50% {
    opacity: 1;
    box-shadow: 0 0 25px rgba(220, 20, 60, 0.8);
  }
}

/* 警示框架 */
.warning-frame {
  position: absolute;
  top: 35px;
  left: 35px;
  right: 35px;
  bottom: 35px;
  pointer-events: none;
  z-index: 1;
}

.frame-edge {
  position: absolute;
  width: 50px;
  height: 50px;
}

.frame-edge::before,
.frame-edge::after {
  content: '';
  position: absolute;
  background: linear-gradient(135deg, rgba(220, 20, 60, 1), rgba(255, 0, 0, 0.5));
  animation: edge-scan 3s ease-in-out infinite;
}

.frame-edge.edge-tl {
  top: 0;
  left: 0;
}

.frame-edge.edge-tl::before {
  top: 0;
  left: 0;
  width: 100%;
  height: 3px;
}

.frame-edge.edge-tl::after {
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
}

.frame-edge.edge-tr {
  top: 0;
  right: 0;
}

.frame-edge.edge-tr::before {
  top: 0;
  right: 0;
  width: 100%;
  height: 3px;
}

.frame-edge.edge-tr::after {
  top: 0;
  right: 0;
  width: 3px;
  height: 100%;
}

.frame-edge.edge-bl {
  bottom: 0;
  left: 0;
}

.frame-edge.edge-bl::before {
  bottom: 0;
  left: 0;
  width: 100%;
  height: 3px;
}

.frame-edge.edge-bl::after {
  bottom: 0;
  left: 0;
  width: 3px;
  height: 100%;
}

.frame-edge.edge-br {
  bottom: 0;
  right: 0;
}

.frame-edge.edge-br::before {
  bottom: 0;
  right: 0;
  width: 100%;
  height: 3px;
}

.frame-edge.edge-br::after {
  bottom: 0;
  right: 0;
  width: 3px;
  height: 100%;
}

@keyframes edge-scan {

  0%,
  100% {
    opacity: 0.4;
    box-shadow: 0 0 10px rgba(220, 20, 60, 0.5);
  }

  50% {
    opacity: 1;
    box-shadow: 0 0 30px rgba(220, 20, 60, 1);
  }
}

/* ==================== 标题区 - 末日警示 ==================== */
.title-section {
  text-align: center;
  margin-bottom: 45px;
  position: relative;
  z-index: 2;
}

.title-main {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  margin-bottom: 12px;
}

.title-cn {
  font-size: 38px;
  font-weight: 900;
  color: #dc143c;
  letter-spacing: 12px;
  text-shadow:
    0 0 20px rgba(220, 20, 60, 1),
    0 0 40px rgba(139, 0, 0, 0.8),
    3px 3px 8px rgba(0, 0, 0, 1);
  position: relative;
  animation: title-danger-glow 3s ease-in-out infinite;
}

@keyframes title-danger-glow {

  0%,
  100% {
    text-shadow:
      0 0 20px rgba(220, 20, 60, 1),
      0 0 40px rgba(139, 0, 0, 0.8),
      3px 3px 8px rgba(0, 0, 0, 1);
  }

  50% {
    text-shadow:
      0 0 30px rgba(255, 0, 0, 1),
      0 0 60px rgba(220, 20, 60, 1),
      3px 3px 8px rgba(0, 0, 0, 1);
  }
}

.title-divider {
  font-size: 28px;
  color: #ff0000;
  font-weight: 700;
  animation: divider-blink 2s ease-in-out infinite;
}

@keyframes divider-blink {

  0%,
  100% {
    opacity: 0.6;
  }

  50% {
    opacity: 1;
  }
}

.title-en {
  font-family: 'Orbitron', sans-serif;
  font-size: 15px;
  font-weight: 500;
  color: #ff6666;
  letter-spacing: 3px;
}

.title-subtitle {
  font-size: 13px;
  color: #ff4444;
  letter-spacing: 4px;
  margin-top: 10px;
  font-weight: 500;
  text-shadow: 0 0 10px rgba(220, 20, 60, 0.5);
}

/* ==================== 表单内容 - 末日输入 ==================== */
.form-content {
  position: relative;
  z-index: 2;
}

.form-field {
  margin-bottom: 28px;
}

.form-field.inline {
  margin-bottom: 22px;
}

.field-label {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.label-cn {
  font-size: 15px;
  font-weight: 700;
  color: #ff6666;
  letter-spacing: 3px;
  text-shadow: 0 0 8px rgba(220, 20, 60, 0.5);
}

.label-en {
  font-family: 'Orbitron', sans-serif;
  font-size: 11px;
  color: #cc4444;
  letter-spacing: 2px;
  font-weight: 500;
}

/* 输入框 - 危险样式 */
.field-input {
  position: relative;
}

.field-input input {
  width: 100%;
  padding: 16px 18px;
  background: rgba(10, 0, 0, 0.7);
  border: 2px solid rgba(220, 20, 60, 0.3);
  border-radius: 4px;
  color: #ff8888;
  font-size: 15px;
  font-weight: 500;
  letter-spacing: 1.5px;
  transition: all 0.3s ease;
  box-sizing: border-box;
  outline: none;
}

.field-input input:focus {
  background: rgba(20, 0, 0, 0.9);
  border-color: #dc143c;
  box-shadow:
    0 0 20px rgba(220, 20, 60, 0.4),
    inset 0 0 10px rgba(220, 20, 60, 0.1);
}

.field-input input::placeholder {
  color: rgba(255, 102, 102, 0.4);
  font-size: 14px;
  letter-spacing: 1px;
}

.input-glow {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 3px;
  background: linear-gradient(90deg, transparent, #dc143c, #ff0000, #dc143c, transparent);
  box-shadow: 0 0 15px rgba(220, 20, 60, 0.8);
  transition: width 0.4s ease;
}

.field-input input:focus~.input-glow {
  width: 100%;
}

/* 角色选择 - 危险卡片 */
.role-selector {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
}

.role-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 22px;
  background: rgba(10, 0, 0, 0.7);
  border: 3px solid rgba(220, 20, 60, 0.3);
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.role-card::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 0;
  height: 0;
  background: rgba(220, 20, 60, 0.2);
  border-radius: 50%;
  transition: all 0.5s ease;
}

.role-card:hover::before {
  width: 250%;
  height: 250%;
}

.role-card:hover {
  border-color: rgba(220, 20, 60, 0.7);
  box-shadow: 0 6px 25px rgba(220, 20, 60, 0.3);
  transform: translateY(-3px);
}

.role-card.active {
  background: rgba(139, 0, 0, 0.3);
  border-color: #dc143c;
  box-shadow:
    0 6px 30px rgba(220, 20, 60, 0.5),
    inset 0 0 20px rgba(220, 20, 60, 0.2);
}

.role-icon {
  font-size: 36px;
  color: #dc143c;
  margin-bottom: 10px;
  transition: all 0.3s ease;
  text-shadow: 0 0 15px rgba(220, 20, 60, 0.8);
}

.role-card.active .role-icon {
  transform: scale(1.3);
  animation: icon-danger-pulse 2s ease-in-out infinite;
}

@keyframes icon-danger-pulse {

  0%,
  100% {
    text-shadow: 0 0 15px rgba(220, 20, 60, 0.8);
  }

  50% {
    text-shadow: 0 0 30px rgba(255, 0, 0, 1);
  }
}

.role-name {
  font-size: 16px;
  font-weight: 700;
  color: #ff6666;
  letter-spacing: 3px;
}

/* 复选框 - 危险样式 */
.checkbox-wrapper {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.checkbox-wrapper input[type="checkbox"] {
  position: absolute;
  opacity: 0;
}

.checkbox-mark {
  width: 20px;
  height: 20px;
  border: 3px solid rgba(220, 20, 60, 0.5);
  background: rgba(10, 0, 0, 0.7);
  margin-right: 12px;
  position: relative;
  transition: all 0.3s ease;
}

.checkbox-mark::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%) scale(0);
  width: 10px;
  height: 10px;
  background: #dc143c;
  box-shadow: 0 0 10px rgba(220, 20, 60, 0.8);
  transition: transform 0.3s ease;
}

.checkbox-wrapper input[type="checkbox"]:checked~.checkbox-mark {
  border-color: #dc143c;
  background: rgba(139, 0, 0, 0.3);
  box-shadow: 0 0 15px rgba(220, 20, 60, 0.4);
}

.checkbox-wrapper input[type="checkbox"]:checked~.checkbox-mark::after {
  transform: translate(-50%, -50%) scale(1);
}

.checkbox-text {
  font-size: 14px;
  color: #cc4444;
  letter-spacing: 1px;
}

/* 消息提示 - 末日警报 */
.message-alert {
  display: flex;
  align-items: center;
  padding: 14px 18px;
  margin-bottom: 22px;
  border-left: 4px solid;
  background: rgba(10, 0, 0, 0.8);
  animation: alert-emergency 0.5s ease-out;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
}

@keyframes alert-emergency {
  from {
    opacity: 0;
    transform: translateX(-30px);
  }

  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.alert-icon {
  font-size: 22px;
  margin-right: 12px;
  font-weight: 900;
  animation: icon-blink 1.5s ease-in-out infinite;
}

@keyframes icon-blink {

  0%,
  100% {
    opacity: 1;
  }

  50% {
    opacity: 0.5;
  }
}

.alert-text {
  font-size: 14px;
  letter-spacing: 1px;
  font-weight: 600;
}

.message-alert.error {
  border-left-color: #dc143c;
  background: rgba(139, 0, 0, 0.2);
  box-shadow: 0 4px 15px rgba(220, 20, 60, 0.3);
}

.message-alert.error .alert-icon {
  color: #ff0000;
  text-shadow: 0 0 10px rgba(220, 20, 60, 0.8);
}

.message-alert.error .alert-text {
  color: #ff6666;
}

.message-alert.success {
  border-left-color: #4caf50;
  background: rgba(76, 175, 80, 0.15);
  box-shadow: 0 4px 15px rgba(76, 175, 80, 0.2);
}

.message-alert.success .alert-icon {
  color: #81c784;
}

.message-alert.success .alert-text {
  color: #a5d6a7;
}

/* 提交按钮 - 末日紧急 */
.submit-button {
  position: relative;
  width: 100%;
  padding: 18px 24px;
  background: linear-gradient(135deg, #8b0000 0%, #dc143c 100%);
  border: 3px solid rgba(220, 20, 60, 0.6);
  border-radius: 4px;
  color: #ffffff;
  cursor: pointer;
  overflow: hidden;
  transition: all 0.4s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
  box-shadow:
    0 6px 25px rgba(139, 0, 0, 0.4),
    inset 0 2px 0 rgba(255, 255, 255, 0.1);
}

.btn-pulse {
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.8s ease;
}

.submit-button:hover .btn-pulse {
  left: 100%;
}

.btn-text-cn {
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 10px;
  position: relative;
  z-index: 1;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.5);
}

.btn-text-en {
  font-family: 'Orbitron', sans-serif;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 3px;
  position: relative;
  z-index: 1;
  opacity: 0.9;
}

.btn-danger-scan {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: repeating-linear-gradient(0deg,
      transparent,
      transparent 3px,
      rgba(255, 255, 255, 0.1) 3px,
      rgba(255, 255, 255, 0.1) 6px);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
}

.submit-button:hover .btn-danger-scan {
  opacity: 1;
  animation: btn-scan-effect 3s linear infinite;
}

@keyframes btn-scan-effect {
  0% {
    transform: translateY(0);
  }

  100% {
    transform: translateY(30px);
  }
}

.submit-button:hover {
  background: linear-gradient(135deg, #a00000 0%, #ff1744 100%);
  border-color: #ff0000;
  box-shadow:
    0 8px 35px rgba(220, 20, 60, 0.6),
    inset 0 2px 0 rgba(255, 255, 255, 0.2);
  transform: translateY(-3px);
}

.submit-button:active {
  transform: translateY(-1px);
}

/* 危险标识 */
.danger-badge {
  position: absolute;
  top: 22px;
  right: 45px;
  width: 75px;
  height: 75px;
  border: 5px solid #dc143c;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transform: rotate(-18deg);
  opacity: 0.85;
  z-index: 3;
  box-shadow:
    0 0 25px rgba(220, 20, 60, 0.6),
    inset 0 0 15px rgba(220, 20, 60, 0.2);
  background: radial-gradient(circle, rgba(139, 0, 0, 0.3) 0%, transparent 70%);
  animation: danger-badge-pulse 2.5s ease-in-out infinite;
}

@keyframes danger-badge-pulse {

  0%,
  100% {
    transform: rotate(-18deg) scale(1);
    opacity: 0.8;
    box-shadow:
      0 0 25px rgba(220, 20, 60, 0.6),
      inset 0 0 15px rgba(220, 20, 60, 0.2);
  }

  50% {
    transform: rotate(-18deg) scale(1.08);
    opacity: 1;
    box-shadow:
      0 0 40px rgba(220, 20, 60, 1),
      inset 0 0 25px rgba(220, 20, 60, 0.4);
  }
}

.danger-badge .badge-icon {
  font-size: 28px;
  color: #ff0000;
  font-weight: 900;
  text-shadow: 0 0 15px rgba(255, 0, 0, 0.8);
  margin-bottom: 2px;
}

.danger-badge .badge-text {
  font-size: 14px;
  font-weight: 900;
  color: #dc143c;
  letter-spacing: 1px;
  text-shadow: 0 0 8px rgba(220, 20, 60, 0.6);
}

/* ==================== 底部切换 - 末日样式 ==================== */
.switch-mode {
  position: relative;
  z-index: 10;
}

.switch-btn {
  background: transparent;
  border: none;
  padding: 12px 24px;
  cursor: pointer;
  position: relative;
}

.switch-text {
  font-size: 14px;
  color: #cc4444;
  letter-spacing: 1.5px;
  transition: color 0.3s ease;
  font-weight: 600;
}

.switch-btn:hover .switch-text {
  color: #dc143c;
  text-shadow: 0 0 10px rgba(220, 20, 60, 0.5);
}

.switch-glow {
  position: absolute;
  bottom: 10px;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, #dc143c, transparent);
  box-shadow: 0 0 10px rgba(220, 20, 60, 0.8);
  transition: width 0.3s ease;
}

.switch-btn:hover .switch-glow {
  width: 85%;
}

/* ==================== 系统标识 - 末日徽章 ==================== */
.system-badge {
  position: fixed;
  bottom: 35px;
  left: 35px;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 14px 24px;
  background: linear-gradient(135deg, rgba(20, 0, 0, 0.95) 0%, rgba(30, 5, 5, 0.95) 100%);
  backdrop-filter: blur(15px);
  border: 2px solid rgba(220, 20, 60, 0.4);
  box-shadow:
    0 6px 25px rgba(0, 0, 0, 0.8),
    0 0 20px rgba(220, 20, 60, 0.2);
  z-index: 20;
}

.system-badge .badge-icon {
  font-size: 26px;
  color: #dc143c;
  font-weight: 900;
  text-shadow: 0 0 15px rgba(220, 20, 60, 0.8);
}

.badge-cn {
  font-size: 14px;
  font-weight: 700;
  color: #ff6666;
  letter-spacing: 2px;
  text-shadow: 0 0 8px rgba(220, 20, 60, 0.4);
}

.badge-en {
  font-family: 'Orbitron', sans-serif;
  font-size: 10px;
  color: #cc4444;
  letter-spacing: 2px;
  margin-top: 2px;
  font-weight: 500;
}

/* ==================== 响应式设计 ==================== */
@media (max-width: 768px) {
  .login-panel {
    width: 100%;
    padding: 45px 35px;
  }

  .title-cn {
    font-size: 28px;
    letter-spacing: 8px;
  }

  .title-en {
    font-size: 13px;
  }

  .system-badge {
    bottom: 25px;
    left: 25px;
    padding: 12px 18px;
  }

  .badge-cn {
    font-size: 12px;
  }

  .role-selector {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .page-container {
    padding: 20px 15px;
  }

  .login-panel {
    padding: 35px 28px;
  }

  .title-cn {
    font-size: 24px;
    letter-spacing: 6px;
  }

  .title-en {
    font-size: 12px;
  }

  .title-main {
    flex-direction: column;
    gap: 10px;
  }

  .title-divider {
    display: none;
  }

  .field-input input {
    padding: 14px 16px;
    font-size: 14px;
  }

  .submit-button {
    padding: 16px 20px;
  }

  .btn-text-cn {
    font-size: 18px;
    letter-spacing: 8px;
  }

  .danger-badge {
    width: 60px;
    height: 60px;
    right: 35px;
  }

  .danger-badge .badge-icon {
    font-size: 22px;
  }

  .danger-badge .badge-text {
    font-size: 12px;
  }

  .system-badge {
    display: none;
  }
}

</style>