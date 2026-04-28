<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const menuItems = [
  { index: '/upload', label: '论文上传' },
  { index: '/papers', label: '论文列表' },
  { index: '/generate', label: '论文生成' },
  { index: '/history', label: '生成历史' },
]

const activeMenu = computed(() => route.path)
</script>

<template>
  <el-container class="app-layout">
    <el-aside class="app-sidebar" width="220px">
      <div class="app-logo">论文生成系统</div>
      <el-menu :default-active="activeMenu" class="app-menu" router>
        <el-menu-item v-for="item in menuItems" :key="item.index" :index="item.index">
          {{ item.label }}
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="app-header">
        <div>
          <h1 class="page-title">个人论文集驱动的 AI 论文生成系统</h1>
          <p class="page-subtitle">Vue3 + Vite + Element Plus 前端骨架</p>
        </div>
      </el-header>

      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>
