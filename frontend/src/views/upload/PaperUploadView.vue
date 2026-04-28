<script setup lang="ts">
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import type { UploadProps } from 'element-plus'
import { ElMessage } from 'element-plus'

const lastUploadResult = ref<{ paperId: number; title: string; parseStatus: string } | null>(null)

const handleSuccess: UploadProps['onSuccess'] = (response) => {
  lastUploadResult.value = response.data
  ElMessage.success('论文上传成功')
}

const handleError: UploadProps['onError'] = () => {
  ElMessage.error('论文上传失败，请检查后端服务是否已启动')
}
</script>

<template>
  <el-card class="page-card">
    <div class="page-toolbar">
      <div>
        <h2 class="page-toolbar-title">论文上传</h2>
        <p class="page-toolbar-desc">支持上传 pdf、docx、txt，当前后端解析已支持 txt。</p>
      </div>
    </div>

    <div class="panel-block">
      <el-upload
        drag
        action="/api/papers/upload"
        name="file"
        :show-file-list="false"
        :on-success="handleSuccess"
        :on-error="handleError"
        accept=".pdf,.docx,.txt"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">拖拽文件到这里，或 <em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">建议先上传 txt 文件，这样可以直接测试解析和切片功能。</div>
        </template>
      </el-upload>
    </div>

    <div v-if="lastUploadResult" class="panel-block">
      <h3 class="panel-title">最近一次上传结果</h3>
      <el-descriptions border :column="1">
        <el-descriptions-item label="论文 ID">{{ lastUploadResult.paperId }}</el-descriptions-item>
        <el-descriptions-item label="标题">{{ lastUploadResult.title }}</el-descriptions-item>
        <el-descriptions-item label="解析状态">{{ lastUploadResult.parseStatus }}</el-descriptions-item>
      </el-descriptions>
    </div>
  </el-card>
</template>
