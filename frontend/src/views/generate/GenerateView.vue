<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { createGenerateTask, getGenerateModelOptions } from '@/api/generate'
import type { GenerateModelOption, GenerateResult } from '@/api/generate'
import { getPaperList } from '@/api/paper'
import type { PaperListItem } from '@/api/paper'

const loading = ref(false)
const result = ref<GenerateResult | null>(null)
const modelOptions = ref<GenerateModelOption[]>([])
const paperOptions = ref<PaperListItem[]>([])
const selectedPreset = ref('')

const formState = reactive({
  topic: '',
  requirements: '',
  paperIds: [] as number[],
  limit: 5,
  model: '',
  baseUrl: '',
  apiKey: '',
  temperature: 0.7,
  previewOnly: true,
})

const selectedModel = computed(() => modelOptions.value.find((item) => item.model === selectedPreset.value))
const hasApiKey = computed(() => Boolean(formState.apiKey.trim()))


function restorePresetValues() {
  if (!selectedPreset.value) {
    return
  }

  handlePresetChange(selectedPreset.value)
  ElMessage.success('已恢复当前预设模型的默认参数')
}

function handlePresetChange(model: string) {
  const target = modelOptions.value.find((item) => item.model === model)

  if (!target) {
    return
  }

  formState.model = target.model
  formState.baseUrl = target.baseUrl
}


function getGenerateErrorMessage(error: any) {
  const detail = error?.response?.data?.detail

  if (typeof detail !== 'string' || !detail) {
    return '生成失败'
  }

  if (detail.includes('连接模型接口超时')) {
    return detail
  }

  if (detail.includes('WinError 10060') || detail.includes('WinError 10061')) {
    return '模型接口连接失败，请检查 Base URL 是否正确、当前网络是否可访问该模型服务。若使用 OpenAI 官方地址，在当前网络环境下可能无法直连。'
  }

  return detail
}

async function loadInitialData() {
  try {
    const [models, papers] = await Promise.all([getGenerateModelOptions(), getPaperList()])
    modelOptions.value = models
    paperOptions.value = papers.filter((item) => item.parseStatus === 'success')

    if (models.length > 0) {
      selectedPreset.value = models[0].model
      formState.model = models[0].model
      formState.baseUrl = models[0].baseUrl
    }
  } catch (error) {
    ElMessage.error('初始化生成页面失败')
  }
}

async function handleSubmit() {
  if (!formState.topic.trim()) {
    ElMessage.warning('请先输入论文主题')
    return
  }

  if (!formState.model.trim()) {
    ElMessage.warning('请先填写模型名称')
    return
  }

  if (!formState.baseUrl.trim()) {
    ElMessage.warning('请先填写 Base URL')
    return
  }

  if (!hasApiKey.value && !formState.previewOnly) {
    formState.previewOnly = true
    ElMessage.info('当前未填写 API Key，已自动切换为 Prompt 预览模式')
  }

  loading.value = true

  try {
    result.value = await createGenerateTask({
      topic: formState.topic,
      requirements: formState.requirements,
      paperIds: formState.paperIds,
      limit: formState.limit,
      model: formState.model,
      baseUrl: formState.baseUrl,
      apiKey: formState.apiKey,
      temperature: formState.temperature,
      previewOnly: formState.previewOnly,
    })
    ElMessage.success(result.value.status === 'success' ? '论文生成成功' : '已生成 Prompt 预览')
  } catch (error: any) {
    ElMessage.error(getGenerateErrorMessage(error))
  } finally {
    loading.value = false
  }
}

onMounted(loadInitialData)
</script>

<template>
  <el-row :gutter="20">
    <el-col :lg="10" :xs="24">
      <el-card class="page-card">
        <div class="page-toolbar">
          <div>
            <h2 class="page-toolbar-title">论文生成</h2>
            <p class="page-toolbar-desc">先支持 Prompt 预览，也可以在请求里带入用户输入的模型 key 直接生成。</p>
          </div>
        </div>

        <el-form label-position="top">
          <el-form-item label="预设模型">
            <div class="inline-actions">
              <el-select v-model="selectedPreset" placeholder="请选择预设模型" @change="handlePresetChange">
                <el-option
                  v-for="item in modelOptions"
                  :key="`${item.provider}-${item.model}`"
                  :label="item.label"
                  :value="item.model"
                />
              </el-select>
              <el-button plain @click="restorePresetValues">恢复预设</el-button>
            </div>
            <div class="meta-text">选中预设后会自动填入模型名称和 Base URL，但下面两个输入框仍然可以手动修改。</div>
            <div class="meta-text">{{ selectedModel?.note }}</div>
          </el-form-item>

          <el-form-item label="模型名称">
            <el-input v-model="formState.model" placeholder="例如：deepseek-chat、gpt-4.1-mini" />
          </el-form-item>

          <el-form-item label="Base URL">
            <el-input v-model="formState.baseUrl" placeholder="请输入模型服务地址" />
            <div class="meta-text">例如 OpenAI 用 `https://api.openai.com`，DeepSeek 用 `https://api.deepseek.com`。</div>
          </el-form-item>

          <el-form-item label="用户输入的 API Key">
            <el-input
              v-model="formState.apiKey"
              type="password"
              show-password
              placeholder="当前只在本次请求中使用，不写入后端配置"
            />
            <div class="meta-text">未填写 API Key 时，系统只会生成 Prompt 预览，不会真正调用模型。</div>
          </el-form-item>

          <el-form-item label="论文主题">
            <el-input v-model="formState.topic" placeholder="请输入新的论文主题" />
          </el-form-item>

          <el-form-item label="写作要求">
            <el-input
              v-model="formState.requirements"
              type="textarea"
              :rows="4"
              placeholder="例如：请输出正式学术论文草稿，包含摘要、关键词、引言、正文、结论。"
            />
          </el-form-item>

          <el-form-item label="参考论文">
            <el-select v-model="formState.paperIds" multiple collapse-tags placeholder="请选择已解析成功的论文">
              <el-option v-for="item in paperOptions" :key="item.id" :label="item.title" :value="item.id" />
            </el-select>
          </el-form-item>

          <el-row :gutter="12">
            <el-col :span="12">
              <el-form-item label="召回数量">
                <el-input-number v-model="formState.limit" :min="1" :max="10" />
              </el-form-item>
            </el-col>

            <el-col :span="12">
              <el-form-item label="temperature">
                <el-slider v-model="formState.temperature" :min="0" :max="2" :step="0.1" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="模式">
            <el-switch
              v-model="formState.previewOnly"
              inline-prompt
              active-text="预览"
              inactive-text="生成"
            />
            <div class="meta-text">
              {{ hasApiKey ? '已填写 API Key，可以选择预览或真实生成。' : '当前未填写 API Key，提交时会自动走预览模式。' }}
            </div>
          </el-form-item>

          <el-button type="primary" :loading="loading" @click="handleSubmit">
            {{ formState.previewOnly ? '生成 Prompt 预览' : '调用模型生成' }}
          </el-button>
        </el-form>
      </el-card>
    </el-col>

    <el-col :lg="14" :xs="24">
      <el-card class="page-card">
        <div class="page-toolbar">
          <div>
            <h2 class="page-toolbar-title">生成结果</h2>
            <p class="page-toolbar-desc">先看 Prompt，再决定是否正式调用模型。</p>
          </div>
        </div>

        <template v-if="result">
          <div class="panel-block">
            <h3 class="panel-title">基础信息</h3>
            <el-descriptions border :column="1">
              <el-descriptions-item label="记录 ID">{{ result.recordId }}</el-descriptions-item>
              <el-descriptions-item label="状态">{{ result.status }}</el-descriptions-item>
              <el-descriptions-item label="模型">{{ result.model }}</el-descriptions-item>
              <el-descriptions-item label="Base URL">{{ result.baseUrl }}</el-descriptions-item>
              <el-descriptions-item label="参考切片数">{{ result.referenceCount }}</el-descriptions-item>
            </el-descriptions>
          </div>

          <div class="panel-block">
            <h3 class="panel-title">Prompt 预览</h3>
            <div class="result-block">{{ result.promptPreview }}</div>
          </div>

          <div class="panel-block" v-if="result.resultText">
            <h3 class="panel-title">模型生成结果</h3>
            <div class="result-block">{{ result.resultText }}</div>
          </div>

          <div class="panel-block">
            <h3 class="panel-title">引用切片</h3>
            <el-collapse>
              <el-collapse-item
                v-for="item in result.references"
                :key="item.chunkId"
                :title="`${item.paperTitle} / 切片 ${item.chunkIndex}`"
                :name="item.chunkId"
              >
                <div class="meta-text">score: {{ item.score }}</div>
                <div class="result-block">{{ item.content }}</div>
              </el-collapse-item>
            </el-collapse>
          </div>
        </template>

        <el-empty v-else description="提交生成表单后，这里会显示 Prompt 预览或模型结果。" />
      </el-card>
    </el-col>
  </el-row>
</template>
