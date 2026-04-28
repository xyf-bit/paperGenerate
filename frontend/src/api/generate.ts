import http from './http'

export interface GenerateModelOption {
  provider: string
  label: string
  model: string
  baseUrl: string
  note: string
}

export interface GenerateReferenceItem {
  chunkId: number
  paperId: number
  paperTitle: string
  chunkIndex: number
  score: number
  content: string
}

export interface GenerateResult {
  recordId: number
  status: string
  topic: string
  model: string
  baseUrl: string
  requirements: string | null
  promptPreview: string
  resultText: string | null
  referenceCount: number
  references: GenerateReferenceItem[]
  createdAt: string
}

export interface GenerateHistoryItem {
  id: number
  topic: string
  status: string
  hasResult: boolean
  referenceCount: number
  createdAt: string
  updatedAt: string
}

export interface GenerateDetail {
  id: number
  topic: string
  requirements: string | null
  status: string
  promptPreview: string | null
  resultText: string | null
  errorMessage: string | null
  referenceChunkIds: number[]
  references: GenerateReferenceItem[]
  createdAt: string
  updatedAt: string
}

export interface GeneratePayload {
  topic: string
  requirements?: string
  paperIds: number[]
  limit: number
  model: string
  baseUrl: string
  apiKey?: string
  temperature: number
  previewOnly: boolean
}

export async function getGenerateModelOptions() {
  const response = await http.get<{ code: number; message: string; data: GenerateModelOption[] }>('/generate/model-options')
  return response.data.data
}

export async function createGenerateTask(payload: GeneratePayload) {
  const response = await http.post<{ code: number; message: string; data: GenerateResult }>('/generate', payload)
  return response.data.data
}

export async function getGenerateHistory() {
  const response = await http.get<{ code: number; message: string; data: GenerateHistoryItem[] }>('/generate')
  return response.data.data
}

export async function getGenerateDetail(recordId: number) {
  const response = await http.get<{ code: number; message: string; data: GenerateDetail }>(`/generate/${recordId}`)
  return response.data.data
}
