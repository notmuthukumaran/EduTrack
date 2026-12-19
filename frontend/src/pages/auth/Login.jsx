import { useState, useRef } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import {
  UserRound, LockKeyhole, Eye, EyeOff, ArrowRight,
  LoaderCircle, ShieldCheck, BookOpen, ChartNoAxesCombined, CalendarCheck,
} from 'lucide-react'
import { toast } from 'sonner'

import { useAuth } from '../../hooks/useAuth'
import { useBranding } from '../../hooks/useBranding'
import InstituteLogo from '../../components/common/InstituteLogo'
import LoadingScreen from '../../components/LoadingScreen'
import { getApiError } from '../../utils/apiError'

export default function Login() {

  const navigate = useNavigate()
  const { login, user, loading } = useAuth()
  const { instituteName, tagline, coverImage, secondaryColor } = useBranding()

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const submitLock = useRef(false)

  async function handleSubmit(event) {

    event.preventDefault()

    if (submitLock.current) return

    submitLock.current = true
    setSubmitting(true)
    setError('')

    try {
      const loggedInUser = await login({ username, password })
      toast.success('Login successful')
      navigate(`/${loggedInUser.role}/dashboard`, { replace: true })
    } catch (error) {
      setError(getApiError(error))
    } finally {
      submitLock.current = false
      setSubmitting(false)
    }
  }

  if (loading) return <LoadingScreen />

  if (user) {
    return <Navigate to={`/${user.role}/dashboard`} replace />
  }

  return (
    <div className="grid min-h-dvh bg-white lg:grid-cols-2">

      {/* Desktop branding */}
      <div
        style={{
          backgroundColor: secondaryColor,
          backgroundImage: coverImage
            ? `linear-gradient(rgba(0,0,0,0.75), rgba(0,0,0,0.75)), url("${coverImage}")`
            : undefined,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
        }}
        className="hidden min-w-0 flex-col justify-between gap-10 p-10 text-white lg:flex xl:p-12"
      >
        <div className="flex items-center gap-3">
          <InstituteLogo size={56} />
          <span className="min-w-0 break-words text-2xl font-bold">{instituteName}</span>
        </div>

        <div>
          <p className="mb-5 text-sm font-semibold uppercase tracking-widest text-blue-300">
            {tagline || 'Institute Management System'}
          </p>
          <h1 className="max-w-xl text-4xl font-bold leading-tight xl:text-5xl">
            Manage learning.<br />Track progress.<br />Build futures.
          </h1>
          <p className="mt-6 max-w-lg leading-relaxed text-slate-200">
            A centralized platform for managing students, trainers, attendance,
            learning progress, fees and institute operations.
          </p>
          <div className="mt-10 space-y-5">
            {[
              { icon: CalendarCheck, text: 'Smart Attendance Management' },
              { icon: BookOpen, text: 'Learning and Progress Tracking' },
              { icon: ChartNoAxesCombined, text: 'Reports and Analytics' },
              { icon: ShieldCheck, text: 'Secure Role-Based Access' },
            ].map((item) => (
              <div key={item.text} className="flex items-center gap-4">
                <div className="shrink-0 rounded-lg bg-slate-800 p-3 text-blue-400">
                  <item.icon size={20} />
                </div>
                <span>{item.text}</span>
              </div>
            ))}
          </div>
        </div>
        <p className="text-sm text-slate-300">© {new Date().getFullYear()} {instituteName}.</p>
      </div>

      {/* Login form */}
      <div className="flex min-w-0 items-center justify-center px-4 py-8 sm:p-12">
        <div className="w-full min-w-0 max-w-md">
          <div className="mb-6 flex items-center gap-3 lg:hidden">
            <InstituteLogo size={48} />
            <span className="min-w-0 break-words text-xl font-bold sm:text-2xl">{instituteName}</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900 sm:text-3xl">Welcome back</h2>
          <p className="mt-2 break-words text-slate-500">Sign in to access your {instituteName} portal.</p>

          {error && (
            <div role="alert" className="mt-6 break-words rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-5 sm:mt-8 sm:space-y-6">
            <div>
              <label htmlFor="username" className="mb-2 block text-sm font-semibold text-slate-700">Username</label>
              <div className="relative">
                <UserRound size={19} className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
                <input
                  id="username"
                  type="text"
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  placeholder="Enter your username"
                  autoComplete="username"
                  autoCapitalize="none"
                  spellCheck={false}
                  required
                  disabled={submitting}
                  className="min-h-12 w-full rounded-xl border border-slate-300 py-3 pl-12 pr-4 text-base outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-100"
                />
              </div>
            </div>

            <div>
              <label htmlFor="password" className="mb-2 block text-sm font-semibold text-slate-700">Password</label>
              <div className="relative">
                <LockKeyhole size={19} className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Enter your password"
                  autoComplete="current-password"
                  required
                  disabled={submitting}
                  className="min-h-12 w-full rounded-xl border border-slate-300 py-3 pl-12 pr-14 text-base outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-100"
                />
                <button
                  type="button"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  onClick={() => setShowPassword((previous) => !previous)}
                  className="absolute right-1 top-1/2 flex h-11 w-11 -translate-y-1/2 items-center justify-center text-slate-500"
                >
                  {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex min-h-12 w-full items-center justify-center gap-3 rounded-xl bg-blue-600 py-3.5 font-semibold text-white transition hover:bg-blue-700 disabled:opacity-60"
            >
              {submitting ? (
                <><LoaderCircle size={20} className="animate-spin" />Signing in...</>
              ) : (
                <>Sign In<ArrowRight size={20} /></>
              )}
            </button>
          </form>

          <div className="mt-6 flex items-center justify-center gap-2 text-sm text-slate-500">
            <ShieldCheck size={17} /> Secure institute portal
          </div>
          <p className="mt-6 text-center text-sm text-slate-500">Need help? Contact your administrator.</p>
        </div>
      </div>
    </div>
  )
}
