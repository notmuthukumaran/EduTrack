import {
  useState,
  useEffect,
  useRef,
} from 'react'

import { useNavigate } from 'react-router-dom'

import {
  Menu,
  ChevronDown,
  LogOut,
  LoaderCircle,
  KeyRound,
  ShieldCheck,
} from 'lucide-react'

import { toast } from 'sonner'

import { useAuth } from '../hooks/useAuth'
import { useBranding } from '../hooks/useBranding'
import { getApiError } from '../utils/apiError'

import InstituteLogo from './common/InstituteLogo'
import NotificationBell from './common/NotificationBell'


export default function Navbar({ onMenuClick }) {

  const { user, logout } = useAuth()

  const { instituteName } = useBranding()

  const navigate = useNavigate()

  const [dropdownOpen, setDropdownOpen] = useState(false)
  const [loggingOut, setLoggingOut] = useState(false)

  const dropdown = useRef(null)


  useEffect(() => {

    function outside(event) {

      if (!dropdown.current?.contains(event.target)) {

        setDropdownOpen(false)

      }

    }


    function escape(event) {

      if (event.key === 'Escape') {

        setDropdownOpen(false)

      }

    }


    document.addEventListener('pointerdown', outside)
    document.addEventListener('keydown', escape)

    return () => {

      document.removeEventListener('pointerdown', outside)
      document.removeEventListener('keydown', escape)

    }

  }, [])


  async function handleLogout() {

    if (loggingOut) return

    setLoggingOut(true)

    try {

      await logout()

      toast.success('Logged out successfully')

      navigate('/login', { replace: true })

    } catch (error) {

      toast.error(getApiError(error))

    } finally {

      setLoggingOut(false)

    }

  }


  function handleChangePassword() {

    setDropdownOpen(false)

    navigate(`/${user.role}/change-password`)

  }


  const name = user.full_name || user.username || 'User'


  return (

    <header className="sticky top-0 z-30 flex min-h-16 items-center justify-between gap-2 border-b border-slate-200 bg-white px-3 py-2 sm:px-6">

      <div className="flex min-w-0 flex-1 items-center gap-2 sm:gap-3">

        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open menu"
          aria-controls="portal-sidebar"
          className="shrink-0 rounded-lg p-2 hover:bg-slate-100 lg:hidden"
        >

          <Menu size={22} />

        </button>


        <div className="hidden shrink-0 sm:block">

          <InstituteLogo size={36} />

        </div>


        <div className="min-w-0">

          <h2 className="truncate text-sm font-bold capitalize text-slate-800 sm:text-base">

            {user.role} Portal

          </h2>

          <p
            className="truncate text-xs text-slate-500"
            title={instituteName}
          >

            {instituteName}

          </p>

        </div>

      </div>


      <div className="flex shrink-0 items-center gap-1 sm:gap-3">

        <NotificationBell />


        <div ref={dropdown} className="relative">

          <button
            type="button"
            onClick={() => setDropdownOpen(previous => !previous)}
            aria-label="Account options"
            aria-expanded={dropdownOpen}
            className="flex items-center gap-2 rounded-xl p-1.5 hover:bg-slate-100"
          >

            <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary/10 font-bold text-primary">

              {name.charAt(0).toUpperCase()}

            </span>


            <div className="hidden max-w-36 text-left md:block">

              <p className="truncate text-sm font-semibold">

                {name}

              </p>

              <p className="text-xs capitalize text-slate-500">

                {user.role}

              </p>

            </div>


            <ChevronDown
              size={15}
              className="hidden text-slate-400 sm:block"
            />

          </button>


          {dropdownOpen && (

            <div className="absolute right-0 mt-2 w-56 max-w-[85vw] rounded-xl border border-slate-200 bg-white p-2 shadow-lg">

              <div className="border-b border-slate-100 p-3">

                <p className="truncate text-sm font-semibold">

                  {name}

                </p>

                <p className="truncate text-xs text-slate-500">

                  {user.email || user.username}

                </p>

              </div>


              <button
                type="button"
                onClick={handleChangePassword}
                disabled={loggingOut}
                className="mt-2 flex w-full items-center gap-3 rounded-lg p-3 text-sm text-slate-700 hover:bg-slate-100"
              >

                <KeyRound size={18} />

                Change Password

              </button>
              {user.role === 'admin' && (

  <button

    type="button"

    disabled={loggingOut}

    onClick={() => {

      setDropdownOpen(false)

      navigate('/admin/password-audit')

    }}

    className="flex w-full items-center gap-3 rounded-lg p-3 text-sm text-slate-700 hover:bg-slate-100"

  >

    <ShieldCheck size={18} />

    Password Audit History

  </button>

)}


              <button
                type="button"
                onClick={handleLogout}
                disabled={loggingOut}
                className="flex w-full items-center gap-3 rounded-lg p-3 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
              >

                {loggingOut

                  ? <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />

                  : <LogOut size={18} />

                }

                {loggingOut ? 'Logging out...' : 'Logout'}

              </button>

            </div>

          )}

        </div>

      </div>

    </header>

  )

}