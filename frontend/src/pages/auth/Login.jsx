import { useState } from 'react'
import { useBranding } from "../../hooks/useBranding";
import InstituteLogo from "../../components/common/InstituteLogo";
import {
  Navigate,
  useNavigate,
} from 'react-router-dom'

import {
  
  UserRound,
  LockKeyhole,
  Eye,
  EyeOff,
  ArrowRight,
  LoaderCircle,
  ShieldCheck,
  BookOpen,
  ChartNoAxesCombined,
  CalendarCheck,
} from 'lucide-react'

import { toast } from 'sonner'

import { useAuth } from '../../hooks/useAuth'

import { getApiError } from '../../utils/apiError'

import LoadingScreen from '../../components/LoadingScreen'


export default function Login() {

  const navigate = useNavigate()

  const { login, user, loading } = useAuth()
  const {
  instituteName,
  tagline,
  coverImage,
  primaryColor,
  secondaryColor,
} = useBranding();

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')


  async function handleSubmit(event) {

    event.preventDefault()

    if (submitting) return

    setSubmitting(true)

    setError('')

    try {

      const loggedInUser = await login({
        username,
        password,
      })

      toast.success('Login successful')

      navigate(
        `/${loggedInUser.role}/dashboard`,
        { replace: true }
      )

    } catch (error) {

      setError(getApiError(error))

    } finally {

      setSubmitting(false)

    }

  }


  if (loading) {

    return <LoadingScreen />

  }


  if (user) {

    return (
      <Navigate
        to={`/${user.role}/dashboard`}
        replace
      />
    )

  }


  return (

    <div className="grid min-h-screen bg-white lg:grid-cols-2">

      {/* Left Branding Section */}

      <div
  style={{
    backgroundColor: secondaryColor,
    backgroundImage: coverImage
      ? `linear-gradient(rgba(0,0,0,0.75), rgba(0,0,0,0.75)), url("${coverImage}")`
      : undefined,
    backgroundSize: "cover",
    backgroundPosition: "center",
  }}
  className="hidden flex-col justify-between p-12 text-white lg:flex"
>

        <div className="flex items-center gap-3">

          <InstituteLogo size={56} />

          <span className="text-2xl font-bold">

            EduTrack

          </span>

        </div>


        <div>

          <p className="mb-5 text-sm font-semibold uppercase tracking-widest text-blue-400">

            {tagline || "Institute Management System"}

          </p>

          <h1 className="max-w-xl text-5xl font-bold leading-tight">

            Manage learning.

            <br />

            Track progress.

            <br />

            Build futures.

          </h1>

          <p className="mt-6 max-w-lg leading-relaxed text-slate-400">

            A centralized platform for managing students,
            trainers, attendance, learning progress,
            fees and institute operations.

          </p>


          <div className="mt-10 space-y-5">

            {[
              {
                icon: CalendarCheck,
                text: 'Smart Attendance Management',
              },
              {
                icon: BookOpen,
                text: 'Learning and Progress Tracking',
              },
              {
                icon: ChartNoAxesCombined,
                text: 'Reports and Analytics',
              },
              {
                icon: ShieldCheck,
                text: 'Secure Role-Based Access',
              },
            ].map((item) => (

              <div
                key={item.text}
                className="flex items-center gap-4"
              >

                <div className="rounded-lg bg-slate-800 p-3 text-blue-400">

                  <item.icon size={20} />

                </div>

                <span className="text-slate-300">

                  {item.text}

                </span>

              </div>

            ))}

          </div>

        </div>


        <p className="text-sm text-slate-500">

          © {new Date().getFullYear()} {instituteName}.

        </p>

      </div>


      {/* Right Login Section */}

      <div className="flex items-center justify-center p-6 sm:p-12">

        <div className="w-full max-w-md">

          <div className="mb-8 flex items-center gap-3 lg:hidden">

            <InstituteLogo size={48} />

            <span className="text-2xl font-bold">

  {instituteName}

</span>

          </div>


          <h2 className="text-3xl font-bold text-slate-900">

            Welcome back

          </h2>

          <p className="mt-2 text-slate-500">

            Sign in to access your {instituteName} portal.

          </p>


          {error && (

            <div
              role="alert"
              className="mt-6 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"
            >

              {error}

            </div>

          )}


          <form
            onSubmit={handleSubmit}
            className="mt-8 space-y-6"
          >

            <div>

              <label
                htmlFor="username"
                className="mb-2 block text-sm font-semibold text-slate-700"
              >

                Username

              </label>

              <div className="relative">

                <UserRound
                  size={19}
                  className="absolute left-4 top-3.5 text-slate-400"
                />

                <input
                  id="username"
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Enter your username"
                  autoComplete="username"
                  required
                  className="w-full rounded-xl border border-slate-300 py-3 pl-12 pr-4 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-100"
                />

              </div>

            </div>


            <div>

              <label
                htmlFor="password"
                className="mb-2 block text-sm font-semibold text-slate-700"
              >

                Password

              </label>

              <div className="relative">

                <LockKeyhole
                  size={19}
                  className="absolute left-4 top-3.5 text-slate-400"
                />

                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  autoComplete="current-password"
                  required
                  className="w-full rounded-xl border border-slate-300 py-3 pl-12 pr-12 outline-none focus:border-blue-600 focus:ring-2 focus:ring-blue-100"
                />

                <button
                  type="button"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-3.5 text-slate-500"
                >

                  {showPassword
                    ? <EyeOff size={20} />
                    : <Eye size={20} />
                  }

                </button>

              </div>

            </div>


            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-3 rounded-xl bg-blue-600 py-3.5 font-semibold text-white transition hover:bg-blue-700 disabled:opacity-60"
            >

              {submitting ? (

                <>

                  <LoaderCircle
                    size={20}
                    className="animate-spin"
                  />

                  Signing in...

                </>

              ) : (

                <>

                  Sign In

                  <ArrowRight size={20} />

                </>

              )}

            </button>

          </form>


          <div className="mt-8 flex items-center justify-center gap-2 text-sm text-slate-400">

            <ShieldCheck size={17} />

            Secure institute portal

          </div>


          <p className="mt-8 text-center text-sm text-slate-500">

            Need help? Contact your administrator.

          </p>

        </div>

      </div>

    </div>

  )

}