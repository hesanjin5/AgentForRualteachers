<template>
  <el-container class="app-container">
    <el-aside width="260px" class="sidebar">
      <div class="logo">
        <h2>乡村教师AI助手</h2>
      </div>
      <el-menu :default-active="activeMenu" router>
        <el-menu-item index="/">
          <el-icon><ChatDotRound /></el-icon>
          <span>智能对话</span>
        </el-menu-item>
        <el-menu-item index="/students">
          <el-icon><User /></el-icon>
          <span>学生管理</span>
        </el-menu-item>
        <el-menu-item index="/analysis">
          <el-icon><DataAnalysis /></el-icon>
          <span>学情分析</span>
        </el-menu-item>
        <el-menu-item index="/lesson">
          <el-icon><Document /></el-icon>
          <span>教案生成</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ChatDotRound, User, DataAnalysis, Document } from '@element-plus/icons-vue'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.app-container {
  height: 100vh;
}
.sidebar {
  background: #f5f7fa;
  border-right: 1px solid #e4e7ed;
}
.logo {
  padding: 20px;
  text-align: center;
  background: #409eff;
  color: white;
}
</style>
