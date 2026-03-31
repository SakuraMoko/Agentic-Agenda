import request from './request'
import type { Project } from '@/types'

function normalizeList<T>(data: any): T[] {
  if (Array.isArray(data)) return data as T[]
  if (Array.isArray(data?.results)) return data.results as T[]
  return []
}

export async function getProjects(): Promise<Project[]> {
  const data = await request.get('/projects/')
  return normalizeList<Project>(data)
}

export function createProject(name: string, color: string): Promise<Project> {
  return request.post('/projects/', { name, color })
}

export function deleteProject(id: number): Promise<void> {
  return request.delete(`/projects/${id}/`)
}
