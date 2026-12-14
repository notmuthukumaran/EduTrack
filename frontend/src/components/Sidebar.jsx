import { NavLink } from 'react-router-dom'

import {
  GraduationCap,
  X,
} from 'lucide-react'

import { useAuth } from '../context/AuthContext'

import { navigation } from '../utils/navigation'


export default function Sidebar({ open, onClose }) {

  const { user } = useAuth()

  const menu = navigation[user.role] || []


  return (

    <>

      {open && (

        <div
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
        />

      )}


      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col bg-slate-950 text-white transition-transform duration-300 lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >

        <div className="flex h-20 items-center justify-between border-b border-slate-800 px-6">

          <div className="flex items-center gap-3">

            <div className="rounded-lg bg-blue-600 p-2">

              <GraduationCap size={26} />

            </div>

            <span className="text-xl font-bold">

              EduTrack

            </span>

          </div>

          <button
            aria-label="Close menu"
            onClick={onClose}
            className="lg:hidden"
          >

            <X size={22} />

          </button>

        </div>


        <div className="px-6 py-5">

          <p className="text-xs font-semibold uppercase tracking-widest text-slate-500">

            {user.role} Portal

          </p>

        </div>


        <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-5">

          {menu.map((item) => (

            <NavLink
              key={item.path}
              to={`/${user.role}/${item.path}`}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`
              }
            >

              <item.icon size={19} />

              {item.name}

            </NavLink>

          ))}

        </nav>


        <div className="border-t border-slate-800 p-5">

          <p className="text-xs text-slate-500">

            EduTrack v1.0

          </p>

          <p className="mt-1 text-xs text-slate-600">

            Institute Management System

          </p>

        </div>

      </aside>

    </>

  )

}