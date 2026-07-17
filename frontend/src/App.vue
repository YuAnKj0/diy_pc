<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo" @click="$router.push('/')">
          <el-icon :size="28" color="#fff"><Cpu /></el-icon>
          <span class="logo-text">DIY 装机系统</span>
        </div>
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          background-color="transparent"
          text-color="#fff"
          active-text-color="#ffd04b"
          class="nav-menu"
          router
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>首页
          </el-menu-item>
          <el-menu-item index="/components">
            <el-icon><Box /></el-icon>配件管理
          </el-menu-item>
          <el-menu-item index="/builder">
            <el-icon><Tools /></el-icon>装机配置
          </el-menu-item>
          <el-menu-item index="/builds">
            <el-icon><Files /></el-icon>装机方案
          </el-menu-item>
        </el-menu>
      </div>
    </el-header>

    <el-main class="app-main">
      <router-view />
    </el-main>

    <el-footer class="app-footer">
      <span>DIY 装机系统 v1.0 · Powered by Vue3 + FastAPI + MySQL8</span>
    </el-footer>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB',
    'Microsoft YaHei', Arial, sans-serif;
  background-color: #f0f2f5;
}

.app-container {
  min-height: 100vh;
}

.app-header {
  background: linear-gradient(135deg, #409eff 0%, #1d6fd1 100%);
  padding: 0;
  height: 64px !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  height: 100%;
  padding: 0 24px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  margin-right: 48px;
}

.logo-text {
  color: #fff;
  font-size: 20px;
  font-weight: bold;
  white-space: nowrap;
}

.nav-menu {
  border-bottom: none !important;
  flex: 1;
}

.app-main {
  max-width: 1400px;
  width: 100%;
  margin: 0 auto;
  padding: 24px;
  min-height: calc(100vh - 128px);
}

.app-footer {
  text-align: center;
  color: #909399;
  font-size: 13px;
  line-height: 60px;
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
}

.el-menu--horizontal > .el-menu-item {
  border-bottom: none !important;
}
</style>
