<template>
  <el-container class="layout">
    <el-aside width="232px" class="aside">
      <div class="logo">
        <div class="logo-badge">
          <el-icon :size="20"><MagicStick /></el-icon>
        </div>
        <div class="logo-text">
          <span class="logo-name">ResumeAI</span>
          <span class="logo-sub">简历解析 · 智能匹配</span>
        </div>
      </div>
      <el-menu router :default-active="$route.path" class="menu">
        <el-menu-item index="/resumes">
          <el-icon><Files /></el-icon>
          <span>简历库</span>
        </el-menu-item>
        <el-menu-item index="/jobs">
          <el-icon><Briefcase /></el-icon>
          <span>岗位管理</span>
        </el-menu-item>
      </el-menu>
      <div class="aside-footer">
        <el-icon :size="14"><Lightning /></el-icon>
        <span>Qwen · LangGraph Agent</span>
      </div>
    </el-aside>
    <el-container class="right">
      <el-header class="header">
        <div>
          <div class="header-title">智能简历解析与岗位匹配系统</div>
          <div class="header-sub">上传简历，AI Agent 自动解析并匹配最佳岗位</div>
        </div>
        <div class="header-badge">
          <span class="dot" />
          AI 服务在线
        </div>
      </el-header>
      <el-main class="main">
        <!-- key forces a fresh instance per route. No mode="out-in": it
             conflicts with lazy-loaded route components and can leave the
             incoming page blank until refresh. -->
        <router-view v-slot="{ Component, route }">
          <transition name="fade">
            <component :is="Component" :key="route.path" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { Briefcase, Files, Lightning, MagicStick } from "@element-plus/icons-vue";
</script>

<style scoped>
.layout {
  height: 100vh;
}
.aside {
  background: linear-gradient(180deg, #1e1b4b 0%, #17203a 100%);
  display: flex;
  flex-direction: column;
  border-right: none;
}
.logo {
  height: 72px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.logo-badge {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--brand-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.45);
  flex-shrink: 0;
}
.logo-text {
  display: flex;
  flex-direction: column;
}
.logo-name {
  color: #fff;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.logo-sub {
  color: #8b93b8;
  font-size: 11px;
  margin-top: 1px;
}
.menu {
  border-right: none;
  background: transparent;
  padding: 12px 12px;
  flex: 1;
}
.menu :deep(.el-menu-item) {
  height: 44px;
  border-radius: 10px;
  margin-bottom: 4px;
  color: #a5aec9;
  transition: all 0.2s ease;
}
.menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.06);
  color: #fff;
}
.menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(79, 70, 229, 0.9), rgba(124, 58, 237, 0.9));
  color: #fff;
  box-shadow: 0 4px 14px rgba(79, 70, 229, 0.4);
}
.aside-footer {
  padding: 14px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  color: #6b7396;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.right {
  background: var(--brand-bg);
}
.header {
  height: 72px;
  background: #fff;
  border-bottom: 1px solid #eef0f7;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}
.header-title {
  font-size: 17px;
  font-weight: 700;
  color: #1e293b;
}
.header-sub {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 3px;
}
.header-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #64748b;
  background: #f1f5f9;
  border-radius: 999px;
  padding: 6px 14px;
}
.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
  animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
  0%,
  100% {
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
  }
  50% {
    box-shadow: 0 0 0 6px rgba(16, 185, 129, 0.08);
  }
}
.main {
  padding: 22px 24px;
}
</style>
