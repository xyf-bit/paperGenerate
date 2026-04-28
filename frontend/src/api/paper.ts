import http from './http'

export interface PaperListItem {
  id: number
  title: string
  fileType: string
  parseStatus: string
  wordCount: number
  createdAt: string
}

export interface PaperChunkItem {
  id: number
  chunkIndex: number
  content: string
  tokenCount: number
  keywords: string | null
  createdAt: string
}

export interface PaperDetail {
  id: number
  title: string
  fileName: string
  fileType: string
  filePath: string
  contentText: string | null
  parseStatus: string
  parseError: string | null
  wordCount: number
  createdAt: string
  updatedAt: string
  chunks: PaperChunkItem[]
}

export interface PaperParseResult {
  paperId: number
  parseStatus: string
  wordCount: number
  chunkCount: number
}

export async function getPaperList() {
  const response = await http.get<{ code: number; message: string; data: PaperListItem[] }>('/papers')
  return response.data.data
}

export async function getPaperDetail(paperId: number) {
  const response = await http.get<{ code: number; message: string; data: PaperDetail }>(`/papers/${paperId}`)
  return response.data.data
}

export async function parsePaper(paperId: number) {
  const response = await http.post<{ code: number; message: string; data: PaperParseResult }>(`/papers/${paperId}/parse`)
  return response.data.data
}
