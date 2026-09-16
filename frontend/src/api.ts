import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export interface Lead {
  id: number
  name: string
  category: string
  phone: string
  address: string
  city: string
  country: string
  country_code: string
  website: string
  rating: number
  reviews_count: number
  source: string
  maps_url: string
  telegram: string
  email: string
  instagram: string
  whatsapp: string
  facebook: string
  opening_hours: string
  status: string
  notes: string
  message_text: string
  message_sent_at: string
  message_template: string
  replied: number
  deal_status: string
  created_at: string
}

export interface Stats {
  total: number
  new_count: number
  contacted: number
  replied: number
  deals: number
  has_phone: number
  by_country: { country_code: string; cnt: number }[]
  by_status: { status: string; cnt: number }[]
}

export interface Template {
  key: string
  label: string
  lang: string
  niche: string
  text: string
}

export const getStats = () => api.get<Stats>('/stats').then(r => r.data)

export const getLeads = (params?: Record<string, string | boolean | number>) =>
  api.get<{ total: number; items: Lead[] }>('/leads', { params }).then(r => r.data)

export const createLead = (data: Partial<Lead>) =>
  api.post('/leads', data).then(r => r.data)

export const updateLead = (id: number, data: Partial<Lead>) =>
  api.patch(`/leads/${id}`, data).then(r => r.data)

export const markSent = (id: number, message_text: string, template_key: string) =>
  api.post(`/leads/${id}/sent`, { message_text, template_key }).then(r => r.data)

export const markReplied = (id: number) =>
  api.post(`/leads/${id}/replied`).then(r => r.data)

export const getTemplates = () =>
  api.get<Template[]>('/templates').then(r => r.data)

export const suggestTemplate = (niche: string, country_code: string) =>
  api.get<{ key: string }>('/templates/suggest', { params: { niche, country_code } }).then(r => r.data.key)

export const renderTemplate = (key: string, name: string) =>
  api.post<{ text: string }>('/templates/render', { key, name }).then(r => r.data.text)

export const getCountries = () =>
  api.get('/search/countries').then(r => r.data)

export interface NicheCategory {
  label: string
  icon: string
  score: number
  why: string
  queries: Record<string, string[]>
}

export const getNiches = () =>
  api.get<Record<string, NicheCategory>>('/niches').then(r => r.data)

export const runSearch = (body: {
  query: string
  niche_key?: string
  country_code: string
  cities: string[]
  source: string
  max_results: number
}) => api.post<{ job_id: string }>('/search/run', body).then(r => r.data)

export const getJob = (job_id: string) =>
  api.get<{ status: string; found: number; log: string[] }>(`/search/job/${job_id}`).then(r => r.data)

export const enrichLead = (id: number) =>
  api.post<{ ok: boolean; found: Record<string, string> }>(`/leads/${id}/enrich`).then(r => r.data)

export const enrichBatch = () =>
  api.post<{ job_id: string }>('/leads/enrich-batch').then(r => r.data)

export const enrichBatchStatus = (job_id: string) =>
  api.get<{ status: string; done: number; total: number; errors: number }>(`/leads/enrich-batch/${job_id}`).then(r => r.data)

export const exportCsvUrl = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : ''
  return `/api/leads/export/csv${qs}`
}

// ─── AI Receptionist ──────────────────────────────────────────────────────────

export interface BotConfig {
  lead_id?: number
  enabled: boolean
  working_hours: string
  services: string
  extra_prompt: string
  voximplant_number: string
}

export interface BotCall {
  id: number
  lead_id: number
  business_name?: string
  city?: string
  caller_phone: string
  duration_sec: number
  transcript: string
  summary: string
  appointment_name: string
  appointment_phone: string
  appointment_time: string
  status: string
  called_at: string
}

export const getBotConfig = (lead_id: number) =>
  api.get<BotConfig>(`/receptionist/config/${lead_id}`).then(r => r.data)

export const saveBotConfig = (lead_id: number, cfg: BotConfig) =>
  api.put<{ ok: boolean }>(`/receptionist/config/${lead_id}`, cfg).then(r => r.data)

export const getBotCalls = (lead_id: number) =>
  api.get<BotCall[]>(`/receptionist/calls/${lead_id}`).then(r => r.data)

export const getAllBotCalls = (limit = 100) =>
  api.get<BotCall[]>(`/receptionist/calls?limit=${limit}`).then(r => r.data)
