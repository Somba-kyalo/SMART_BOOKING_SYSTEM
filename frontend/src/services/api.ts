const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api/v1'

export type ApiOptions = {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  body?: unknown
  allowAnonymous?: boolean
}

export async function api<T>(path: string, options: ApiOptions = {}): Promise<T> {
  const access = localStorage.getItem('smartbook_access')
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (access && !options.allowAnonymous) {
    headers.Authorization = `Bearer ${access}`
  }

  const response = await fetch(`${API_URL}${path}`, {
    method: options.method ?? 'GET',
    headers,
    body: options.body ? JSON.stringify(options.body) : undefined,
  })

  if (response.status === 204) {
    return undefined as T
  }
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(
      typeof data.detail === 'string'
        ? data.detail
        : data.detail?.[0]
          ? String(data.detail[0])
          : 'The request could not be completed.',
    )
  }
  return data as T
}
