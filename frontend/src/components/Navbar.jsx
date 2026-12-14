import { useState } from 'react'

import {
  Link,
  useNavigate,
} from 'react-router-dom'

import {
  Menu,
  Bell,
  ChevronDown,
  LogOut,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import { useAuth } from '../context/AuthContext'

import { getApiError } from '../utils/apiError'


export default function Navbar({ onMenuClick }) {

  const { user, logout } = useAuth()

  const navigate = useNavigate()

  const [dropdownOpen, setDropdownOpen] = useState(false)
  const [loggingOut, setLoggingOut] = useState(false)


  async function handleLogout() {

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


  const name = user.full_name || user.username

  const initial = name.charAt(0).toUpperCase()


  return (

    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-8">

      <div className="flex items-center gap-4">

        <button
          onClick={onMenuClick}
          aria-label="Open menu"
          className="rounded-lg p-2 hover:bg-slate-100 lg:hidden"
        >

          <Menu size={24} />

        </button>

        <div>

          <h2 className="font-bold capitalize text-slate-800">

            {user.role} Portal

          </h2>

          <p className="hidden text-xs text-slate-500 sm:block">

            EduTrack Management System

          </p>

        </div>

      </div>


      <div className="flex items-center gap-4">

        <Link
          to={`/${user.role}/notifications`}
          aria-label="Notifications"
          className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
        >

          <Bell size={22} />

        </Link>


        <div className="relative">

          <button
            onClick={() => setDropdownOpen(!dropdownOpen)}
            aria-expanded={dropdownOpen}
            className="flex items-center gap-3 rounded-xl p-2 hover:bg-slate-100"
          >

            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-100 font-bold text-blue-700">

              {initial}

            </div>

            <div className="hidden text-left sm:block">

              <p className="text-sm font-semibold text-slate-800">

                {name}

              </p>

              <p className="text-xs capitalize text-slate-500">

                {user.role}

              </p>

            </div>

            <ChevronDown
              size={16}
              className="text-slate-400"
            />

          </button>


          {dropdownOpen && (

            <div className="absolute right-0 mt-3 w-56 rounded-xl border border-slate-200 bg-white p-2 shadow-lg">

              <div className="border-b border-slate-100 p-3">

                <p className="truncate text-sm font-semibold">

                  {name}

                </p>

                <p className="truncate text-xs text-slate-500">

                  {user.email || user.username}

                </p>

              </div>

              <button
                onClick={handleLogout}
                disabled={loggingOut}
                className="mt-2 flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
              >

                {loggingOut
                  ? <LoaderCircle size={18} className="animate-spin" />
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