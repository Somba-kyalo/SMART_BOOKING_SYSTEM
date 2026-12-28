import { create } from 'zustand'

type User = {
  id: string
  full_name: string
  email: string
  role: 'customer' | 'staff' | 'business_owner' | 'platform_admin'
}

type AuthState = {
  user: User | null
  access: string | null
  refresh: string | null
  setSession: (access: string, refresh: string) => Promise<void>
  logout: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  access: localStorage.getItem('smartbook_access'),
  refresh: localStorage.getItem('smartbook_refresh'),
  setSession: async (access, refresh) => {
    localStorage.setItem('smartbook_access', access)
    localStorage.setItem('smartbook_refresh', refresh)
    const response = await fetch(
      `${import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api/v1'}/auth/me/`,
      { headers: { Authorization: `Bearer ${access}` } },
    )
    if (!response.ok) throw new Error('Unable to restore the session.')
    set({ user: await response.json(), access, refresh })
  },
  logout: async () => {
    const refresh = get().refresh
    if (refresh) {
      await fetch(
        `${import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api/v1'}/auth/logout/`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${get().access}`,
          },
          body: JSON.stringify({ refresh }),
        },
      ).catch(() => undefined)
    }
    localStorage.removeItem('smartbook_access')
    localStorage.removeItem('smartbook_refresh')
    set({ user: null, access: null, refresh: null })
  },
}))
