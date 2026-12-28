import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import type { ReactNode } from 'react'
import {
  BrowserRouter,
  Link,
  Navigate,
  Route,
  Routes,
  useNavigate,
} from 'react-router-dom'
import {
  CalendarDays,
  Clock3,
  LayoutDashboard,
  LogOut,
  MessageCircle,
  Package,
  ParkingCircle,
  Search,
  ShieldCheck,
  ShoppingBag,
  Sparkles,
  Star,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { api } from './services/api'
import { useAuthStore } from './stores/auth'

type Booking = {
  id: string
  reference: string
  status: string
  starts_at: string
  queue_number: number | null
  queue_status: string | null
}

function Brand() {
  return (
    <Link to="/" className="flex items-center gap-2 font-bold text-[#111827]">
      <span className="grid size-9 place-items-center rounded-xl bg-[#2563EB] text-white">
        <Sparkles size={18} />
      </span>
      SmartBook
    </Link>
  )
}

function LandingPage() {
  const user = useAuthStore((state) => state.user)
  return (
    <main className="min-h-screen bg-[#f8fafc]">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5 md:px-8">
        <Brand />
        <div className="flex items-center gap-2">
          {user ? (
            <Link
              to="/dashboard"
              className="rounded-lg bg-[#111827] px-4 py-2 text-sm font-semibold text-white"
            >
              Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="hidden rounded-lg px-4 py-2 text-sm font-semibold text-[#64748B] sm:block">
                Sign in
              </Link>
              <Link to="/register" className="rounded-lg bg-[#111827] px-4 py-2 text-sm font-semibold text-white">
                Get started
              </Link>
            </>
          )}
        </div>
      </nav>

      <section className="mx-auto grid max-w-7xl items-center gap-12 px-5 pb-16 pt-12 md:px-8 lg:grid-cols-[1.05fr_.95fr] lg:pt-20">
        <div>
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-[#dbeafe] bg-white px-3 py-1 text-xs font-semibold text-[#2563EB] shadow-sm">
            <span className="size-2 rounded-full bg-[#10B981]" />
            Intelligent booking and queue management
          </div>
          <h1 className="max-w-3xl text-4xl font-bold leading-[1.05] tracking-tight text-[#111827] md:text-6xl">
            Your time matters. <span className="text-[#2563EB]">Own the queue.</span>
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-[#64748B]">
            Book appointments, track live queues, order products and manage every service business
            from one secure platform.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link to="/dashboard" className="rounded-xl bg-[#2563EB] px-6 py-3.5 text-center text-sm font-semibold text-white shadow-lg shadow-blue-200">
              Find a business
            </Link>
            <Link to="/business" className="rounded-xl border border-[#dbe3ef] bg-white px-6 py-3.5 text-center text-sm font-semibold text-[#172033]">
              Manage your business
            </Link>
          </div>
        </div>

        <div className="rounded-[28px] border border-white bg-[#111827] p-5 shadow-2xl shadow-slate-300 md:p-7">
          <div className="rounded-2xl bg-white p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-[#94a3b8]">Live appointment</p>
                <p className="mt-1 text-xl font-bold text-[#111827]">Premium Cuts</p>
              </div>
              <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-600">On track</span>
            </div>
            <div className="mt-8 rounded-2xl bg-[#f8fafc] px-5 py-6 text-center">
              <p className="text-sm text-[#64748B]">Current queue number</p>
              <p className="mt-1 text-6xl font-bold tracking-tight text-[#2563EB]">B012</p>
              <p className="mt-3 text-sm font-medium text-[#172033]">3 customers ahead</p>
            </div>
            <div className="mt-5 h-2 overflow-hidden rounded-full bg-[#e2e8f0]">
              <div className="h-full w-[68%] rounded-full bg-[#10B981]" />
            </div>
            <div className="mt-3 flex justify-between text-xs text-[#64748B]">
              <span>Checked in</span>
              <span>Estimated 18 min</span>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-5 pb-20 md:px-8">
        <div className="grid gap-4 md:grid-cols-3">
          {[
            [CalendarDays, 'Instant appointments', 'Choose a service, professional and convenient time.'],
            [Clock3, 'Live queue tracking', 'Know your position and expected waiting time.'],
            [ShieldCheck, 'Secure operations', 'Tenant isolation, verified payments and role-based access.'],
          ].map(([Icon, title, text]) => {
            const FeatureIcon = Icon as LucideIcon
            return (
            <article key={String(title)} className="rounded-2xl border border-[#e2e8f0] bg-white p-6 shadow-sm">
              <span className="grid size-10 place-items-center rounded-xl bg-[#eff6ff] text-[#2563EB]">
                <FeatureIcon size={20} />
              </span>
              <h2 className="mt-5 font-bold text-[#111827]">{String(title)}</h2>
              <p className="mt-2 text-sm leading-6 text-[#64748B]">{String(text)}</p>
            </article>
            )
          })}
        </div>
      </section>
    </main>
  )
}

function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const navigate = useNavigate()
  const setSession = useAuthStore((state) => state.setSession)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError('')
    const form = new FormData(event.currentTarget)
    try {
      if (mode === 'register') {
        await api('/auth/register/', {
          method: 'POST',
          allowAnonymous: true,
          body: {
            full_name: form.get('full_name'),
            email: form.get('email'),
            phone_number: form.get('phone_number'),
            password: form.get('password'),
            password_confirmation: form.get('password_confirmation'),
          },
        })
      }
      const tokens = await api<{ access: string; refresh: string }>('/auth/login/', {
        method: 'POST',
        allowAnonymous: true,
        body: { email: form.get('email'), password: form.get('password') },
      })
      await setSession(tokens.access, tokens.refresh)
      navigate('/dashboard')
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Authentication failed.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#f8fafc] px-5">
      <form onSubmit={submit} className="w-full max-w-md rounded-3xl border border-[#e2e8f0] bg-white p-7 shadow-xl">
        <Brand />
        <h1 className="mt-8 text-3xl font-bold text-[#111827]">{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
        <p className="mt-2 text-sm text-[#64748B]">
          {mode === 'login' ? 'Sign in to manage your bookings.' : 'Join SmartBook and start booking.'}
        </p>
        {mode === 'register' && (
          <input name="full_name" required placeholder="Full name" className="mt-6 w-full rounded-xl border border-[#dbe3ef] px-4 py-3 outline-none focus:border-[#2563EB]" />
        )}
        <input name="email" type="email" required placeholder="Email address" className="mt-4 w-full rounded-xl border border-[#dbe3ef] px-4 py-3 outline-none focus:border-[#2563EB]" />
        {mode === 'register' && (
          <input name="phone_number" required placeholder="Phone number" className="mt-4 w-full rounded-xl border border-[#dbe3ef] px-4 py-3 outline-none focus:border-[#2563EB]" />
        )}
        <input name="password" type="password" required placeholder="Password" className="mt-4 w-full rounded-xl border border-[#dbe3ef] px-4 py-3 outline-none focus:border-[#2563EB]" />
        {mode === 'register' && (
          <input name="password_confirmation" type="password" required placeholder="Confirm password" className="mt-4 w-full rounded-xl border border-[#dbe3ef] px-4 py-3 outline-none focus:border-[#2563EB]" />
        )}
        {error && <p className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <button disabled={busy} className="mt-6 w-full rounded-xl bg-[#2563EB] px-4 py-3 font-semibold text-white disabled:opacity-60">
          {busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}
        </button>
        <Link to={mode === 'login' ? '/register' : '/login'} className="mt-5 block text-center text-sm font-semibold text-[#2563EB]">
          {mode === 'login' ? 'Create an account' : 'Already have an account? Sign in'}
        </Link>
      </form>
    </main>
  )
}

function AppShell({ children }: { children: ReactNode }) {
  const user = useAuthStore((state) => state.user)
  const logout = useAuthStore((state) => state.logout)
  if (!user) return <Navigate to="/login" replace />
  return (
    <div className="min-h-screen bg-[#f8fafc] md:flex">
      <aside className="border-b border-[#e2e8f0] bg-white px-5 py-4 md:min-h-screen md:w-64 md:border-b-0 md:border-r">
        <Brand />
        <nav className="mt-7 flex gap-2 overflow-x-auto md:flex-col">
          {[
            [LayoutDashboard, 'Dashboard', '/dashboard'],
            [CalendarDays, 'Appointments', '/dashboard'],
            [Clock3, 'Live queue', '/queue'],
            [ShoppingBag, 'Shop', '/shop'],
            [ParkingCircle, 'Parking', '/parking'],
            [MessageCircle, 'Messages', '/messages'],
          ].map(([Icon, label, to]) => {
            const NavIcon = Icon as LucideIcon
            return (
              <Link key={String(label)} to={String(to)} className="flex shrink-0 items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold text-[#64748B] hover:bg-[#f8fafc] hover:text-[#2563EB]">
                <NavIcon size={18} />
                {String(label)}
              </Link>
            )
          })}
        </nav>
        <button
          onClick={() => void logout().then(() => window.location.assign('/'))}
          className="mt-5 flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold text-red-600 md:absolute md:bottom-5 md:w-52"
        >
          <LogOut size={18} />
          Sign out
        </button>
      </aside>
      <main className="min-w-0 flex-1 p-5 md:p-8">
        <header className="mb-8 flex items-center justify-between">
          <div>
            <p className="text-sm text-[#64748B]">Welcome back</p>
            <p className="font-bold text-[#111827]">{user.full_name}</p>
          </div>
          <div className="size-10 rounded-full bg-[#111827] text-center text-sm font-bold leading-10 text-white">
            {user.full_name.slice(0, 1).toUpperCase()}
          </div>
        </header>
        {children}
      </main>
    </div>
  )
}

function CustomerDashboard() {
  const [bookings, setBookings] = useState<Booking[]>([])
  const [error, setError] = useState('')

  useEffect(() => {
    api<Booking[]>('/bookings/')
      .then(setBookings)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'Unable to load bookings'))
  }, [])

  const revenue = [
    { name: 'Mon', value: 30 },
    { name: 'Tue', value: 48 },
    { name: 'Wed', value: 42 },
    { name: 'Thu', value: 67 },
    { name: 'Fri', value: 58 },
    { name: 'Sat', value: 82 },
    { name: 'Sun', value: 71 },
  ]

  return (
    <div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          [CalendarDays, 'Appointments', bookings.length],
          [Clock3, 'Waiting now', bookings.filter((booking) => booking.queue_status === 'waiting').length],
          [Star, 'Loyalty points', 240],
          [Package, 'Orders', 3],
        ].map(([Icon, label, value]) => {
          const StatIcon = Icon as LucideIcon
          return (
            <article key={String(label)} className="rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
              <span className="grid size-9 place-items-center rounded-lg bg-[#eff6ff] text-[#2563EB]"><StatIcon size={18} /></span>
              <p className="mt-5 text-sm text-[#64748B]">{String(label)}</p>
              <p className="mt-1 text-2xl font-bold text-[#111827]">{String(value)}</p>
            </article>
          )
        })}
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.4fr_.6fr]">
        <section className="rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-[#111827]">Activity</h2>
            <span className="text-xs text-[#64748B]">This week</span>
          </div>
          <div className="mt-5 h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={revenue}>
                <defs>
                  <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#2563EB" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="#2563EB" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="name" axisLine={false} tickLine={false} />
                <YAxis axisLine={false} tickLine={false} />
                <Tooltip />
                <Area type="monotone" dataKey="value" stroke="#2563EB" strokeWidth={3} fill="url(#colorValue)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
          <h2 className="font-bold text-[#111827]">Your appointments</h2>
          {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
          <div className="mt-4 space-y-3">
            {bookings.map((booking) => (
              <Link key={booking.id} to={`/queue/${booking.id}`} className="block rounded-xl bg-[#f8fafc] p-4">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#111827]">{booking.reference}</span>
                  <span className="text-xs font-semibold text-[#2563EB]">{booking.status}</span>
                </div>
                <p className="mt-2 text-sm text-[#64748B]">
                  {booking.queue_number ? `Queue ${booking.queue_number}` : 'Queue assigned'}
                </p>
              </Link>
            ))}
            {!error && bookings.length === 0 && (
              <div className="rounded-xl border border-dashed border-[#dbe3ef] p-6 text-center">
                <p className="font-semibold text-[#172033]">No appointments yet</p>
                <button className="mt-3 rounded-lg bg-[#2563EB] px-4 py-2 text-sm font-semibold text-white">Find a service</button>
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  )
}

function QueuePage() {
  const [bookingId, setBookingId] = useState('')
  const [result, setResult] = useState<Record<string, unknown> | null>(null)
  const [error, setError] = useState('')

  async function track(event: FormEvent) {
    event.preventDefault()
    setError('')
    try {
      const queueEntries = await api<Booking[]>('/bookings/')
      const booking = queueEntries.find((item) => item.reference === bookingId || item.id === bookingId)
      if (!booking) throw new Error('Booking not found.')
      setResult({
        reference: booking.reference,
        queue_number: booking.queue_number,
        status: booking.queue_status,
      })
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to track queue')
    }
  }

  return (
    <section className="mx-auto max-w-2xl">
      <form onSubmit={track} className="rounded-2xl border border-[#e2e8f0] bg-white p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-[#111827]">Live queue tracker</h1>
        <div className="mt-5 flex gap-2">
          <input value={bookingId} onChange={(event) => setBookingId(event.target.value)} placeholder="Booking reference or ID" className="min-w-0 flex-1 rounded-xl border border-[#dbe3ef] px-4 py-3" />
          <button className="rounded-xl bg-[#2563EB] px-5 font-semibold text-white"><Search size={18} /></button>
        </div>
        {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
      </form>
      {result && (
        <div className="mt-6 rounded-[28px] bg-[#111827] p-6 text-white">
          <p className="text-sm text-slate-400">{String(result.reference)}</p>
          <p className="mt-3 text-6xl font-bold text-white">{String(result.queue_number ?? '--')}</p>
          <p className="mt-3 text-sm capitalize text-emerald-400">{String(result.status)}</p>
        </div>
      )}
    </section>
  )
}

function ModulePage({ title, description, icon }: { title: string; description: string; icon: typeof ShoppingBag }) {
  const Icon = icon
  return (
    <section className="mx-auto max-w-5xl">
      <div className="flex items-center gap-4 rounded-2xl border border-[#e2e8f0] bg-white p-6 shadow-sm">
        <span className="grid size-12 place-items-center rounded-xl bg-[#eff6ff] text-[#2563EB]"><Icon size={22} /></span>
        <div>
          <h1 className="text-2xl font-bold text-[#111827]">{title}</h1>
          <p className="mt-1 text-sm text-[#64748B]">{description}</p>
        </div>
      </div>
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[1, 2, 3].map((item) => (
          <article key={item} className="rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
            <div className="h-28 rounded-xl bg-gradient-to-br from-[#eff6ff] to-[#f8fafc]" />
            <p className="mt-4 font-bold text-[#111827]">{title} item {item}</p>
            <p className="mt-1 text-sm text-[#64748B]">Available and ready to manage.</p>
          </article>
        ))}
      </div>
    </section>
  )
}

function BusinessDashboard() {
  const metrics = [
    { label: 'Appointments', value: '128' },
    { label: 'Revenue', value: 'KES 284K' },
    { label: 'Staff', value: '12' },
    { label: 'Avg. wait', value: '14 min' },
  ]
  const chart = [
    { name: 'Mon', value: 30 },
    { name: 'Tue', value: 48 },
    { name: 'Wed', value: 42 },
    { name: 'Thu', value: 67 },
    { name: 'Fri', value: 58 },
    { name: 'Sat', value: 82 },
  ]
  return (
    <div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => (
          <article key={metric.label} className="rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
            <p className="text-sm text-[#64748B]">{metric.label}</p>
            <p className="mt-2 text-2xl font-bold text-[#111827]">{metric.value}</p>
          </article>
        ))}
      </div>
      <section className="mt-6 rounded-2xl border border-[#e2e8f0] bg-white p-5 shadow-sm">
        <h2 className="font-bold text-[#111827]">Weekly revenue</h2>
        <div className="mt-5 h-72">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chart}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
              <XAxis dataKey="name" axisLine={false} tickLine={false} />
              <YAxis axisLine={false} tickLine={false} />
              <Tooltip />
              <Area type="monotone" dataKey="value" stroke="#10B981" strokeWidth={3} fill="#10B98120" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </section>
    </div>
  )
}

function ProtectedRoute({ children }: { children: ReactNode }) {
  const user = useAuthStore((state) => state.user)
  const access = useAuthStore((state) => state.access)
  const setSession = useAuthStore((state) => state.setSession)
  const refresh = useAuthStore((state) => state.refresh)

  useEffect(() => {
    if (!user && access && refresh) {
      void setSession(access, refresh).catch(() => {
        localStorage.removeItem('smartbook_access')
        localStorage.removeItem('smartbook_refresh')
      })
    }
  }, [access, refresh, setSession, user])

  if (!user && access) return null
  if (!user) return <Navigate to="/login" replace />
  return <AppShell>{children}</AppShell>
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<AuthPage mode="login" />} />
        <Route path="/register" element={<AuthPage mode="register" />} />
        <Route path="/dashboard" element={<ProtectedRoute><CustomerDashboard /></ProtectedRoute>} />
        <Route path="/queue" element={<ProtectedRoute><QueuePage /></ProtectedRoute>} />
        <Route path="/shop" element={<ProtectedRoute><ModulePage title="Product shop" description="Browse products and track waiting-room orders." icon={ShoppingBag} /></ProtectedRoute>} />
        <Route path="/parking" element={<ProtectedRoute><ModulePage title="Parking reservations" description="Reserve, monitor and release parking spaces." icon={ParkingCircle} /></ProtectedRoute>} />
        <Route path="/messages" element={<ProtectedRoute><ModulePage title="Messages" description="Secure booking conversations and staff support." icon={MessageCircle} /></ProtectedRoute>} />
        <Route path="/business" element={<ProtectedRoute><BusinessDashboard /></ProtectedRoute>} />
        <Route path="/admin" element={<ProtectedRoute><ModulePage title="Platform administration" description="Approve businesses, manage subscriptions and monitor the platform." icon={ShieldCheck} /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
