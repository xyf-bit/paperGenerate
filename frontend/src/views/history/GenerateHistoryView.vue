<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getGenerateDetail, getGenerateHistory } from '@/api/generate'
import type { GenerateDetail, GenerateHistoryItem } from '@/api/generate'

const loading = ref(false)
const records = ref<GenerateHistoryItem[]>([])
const detailVisible = ref(false)
const detailLoading = ref(false)
const detail = ref<GenerateDetail | null>(null)

async function loadHistory() {
  loading.value = true

  try {
    records.value = await getGenerateHistory()
  } catch (error) {
    ElMessage.error('获取生成历史失败')
  } finally {
    loading.value = false
  }
}

async function openDetail(recordId: number) {
  detailVisible.value = true
  detailLoading.value = true

  try {
    detail.value = await getGenerateDetail(recordId)
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '获取生成详情失败')
  } finally {
    detailLoading.value = false
  }
}

onMounted(loadHistory)
</script>

<template>
  <el-card class="page-card">
    <div class="page-toolbar">
      <div>
        <h2 class="page-toolbar-title">生成历史</h2>
        <p class="page-toolbar-desc">查看历史生成记录、Prompt 和引用切片。</p>
      </div>

      <el-button type="primary" @click="loadHistory">刷新历史</el-button>
    </div>

    <el-table v-loading="loading" :data="records" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="topic" label="主题" min-width="220" />
      <el-table-column prop="status" label="状态" width="120" />
      <el-table-column prop="hasResult" label="有结果" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.hasResult ? 'success' : 'info'">
            {{ scope.row.hasResult ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="referenceCount" label="引用数" width="100" />
      <el-table-column prop="createdAt" label="创建时间" min-width="180" />
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="scope">
          <el-button link type="primary" @click="openDetail(scope.row.id)">查看</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-drawer v-model="detailVisible" title="生成详情" size="55%">
    <el-skeleton v-if="detailLoading" :rows="8" animated />

    <template v-else-if="detail">
      <el-descriptions border :column="1">
        <el-descriptions-item label="主题">{{ detail.topic }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ detail.status }}</el-descriptions-item>
        <el-descriptions-item label="错误信息">{{ detail.errorMessage || '-' }}</el-descriptions-item>
        <el-descriptions-item label="引用切片 ID">{{ detail.referenceChunkIds.join(', ') || '-' }}</el-descriptions-item>
      </el-descriptions>

      <div class="panel-block">
        <h3 class="panel-title">Prompt 预览</h3>
        <div class="result-block">{{ detail.promptPreview || '暂无 Prompt' }}</div>
      </div>

      <div class="panel-block">
        <h3 class="panel-title">模型结果</h3>
        <div class="result-block">{{ detail.resultText || '当前还没有真实生成结果' }}</div>
      </div>

      <div class="panel-block">
        <h3 class="panel-title">引用切片</h3>
        <el-collapse>
          <el-collapse-item
            v-for="item in detail.references"
            :key="item.chunkId"
            :title="`${item.paperTitle} / 切片 ${item.chunkIndex}`"
            :name="item.chunkId"
          >
            <div class="result-block">{{ item.content }}</div>
          </el-collapse-item>
        </el-collapse>
      </div>
    </template>
  </el-drawer>
</template>
