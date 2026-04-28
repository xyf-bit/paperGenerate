<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getPaperDetail, getPaperList, parsePaper } from '@/api/paper'
import type { PaperDetail, PaperListItem } from '@/api/paper'

const loading = ref(false)
const papers = ref<PaperListItem[]>([])
const detailVisible = ref(false)
const detailLoading = ref(false)
const paperDetail = ref<PaperDetail | null>(null)

async function loadPaperList() {
  loading.value = true

  try {
    papers.value = await getPaperList()
  } catch (error) {
    ElMessage.error('获取论文列表失败')
  } finally {
    loading.value = false
  }
}

async function openPaperDetail(paperId: number) {
  detailVisible.value = true
  detailLoading.value = true

  try {
    paperDetail.value = await getPaperDetail(paperId)
  } catch (error) {
    ElMessage.error('获取论文详情失败')
  } finally {
    detailLoading.value = false
  }
}

async function handleParse(paperId: number) {
  try {
    await parsePaper(paperId)
    ElMessage.success('解析成功')
    await loadPaperList()

    if (paperDetail.value?.id === paperId) {
      await openPaperDetail(paperId)
    }
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '解析失败')
  }
}

onMounted(loadPaperList)
</script>

<template>
  <el-card class="page-card">
    <div class="page-toolbar">
      <div>
        <h2 class="page-toolbar-title">论文列表</h2>
        <p class="page-toolbar-desc">查看已上传论文、手动触发解析、查看切片详情。</p>
      </div>

      <el-button type="primary" @click="loadPaperList">刷新列表</el-button>
    </div>

    <el-table v-loading="loading" :data="papers" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" min-width="220" />
      <el-table-column prop="fileType" label="文件类型" width="120" />
      <el-table-column prop="parseStatus" label="解析状态" width="120" />
      <el-table-column prop="wordCount" label="字数" width="100" />
      <el-table-column prop="createdAt" label="创建时间" min-width="180" />
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="scope">
          <el-space>
            <el-button link type="primary" @click="openPaperDetail(scope.row.id)">查看详情</el-button>
            <el-button link type="success" @click="handleParse(scope.row.id)">执行解析</el-button>
          </el-space>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-drawer v-model="detailVisible" title="论文详情" size="55%">
    <el-skeleton v-if="detailLoading" :rows="8" animated />

    <template v-else-if="paperDetail">
      <el-descriptions border :column="1">
        <el-descriptions-item label="标题">{{ paperDetail.title }}</el-descriptions-item>
        <el-descriptions-item label="文件名">{{ paperDetail.fileName }}</el-descriptions-item>
        <el-descriptions-item label="解析状态">{{ paperDetail.parseStatus }}</el-descriptions-item>
        <el-descriptions-item label="字数">{{ paperDetail.wordCount }}</el-descriptions-item>
        <el-descriptions-item label="错误信息">{{ paperDetail.parseError || '-' }}</el-descriptions-item>
      </el-descriptions>

      <div class="panel-block">
        <h3 class="panel-title">全文内容</h3>
        <div class="result-block">{{ paperDetail.contentText || '当前还没有解析结果' }}</div>
      </div>

      <div class="panel-block">
        <h3 class="panel-title">切片列表</h3>
        <el-collapse>
          <el-collapse-item
            v-for="chunk in paperDetail.chunks"
            :key="chunk.id"
            :title="`切片 ${chunk.chunkIndex} / tokenCount ${chunk.tokenCount}`"
            :name="chunk.id"
          >
            <div class="result-block">{{ chunk.content }}</div>
          </el-collapse-item>
        </el-collapse>
      </div>
    </template>
  </el-drawer>
</template>
