import { NavLink } from "react-router-dom";
import { X } from "lucide-react";

import { useAuth } from "../hooks/useAuth";
import { useBranding } from "../hooks/useBranding";

import { navigation } from "../utils/navigation";

import InstituteLogo from "./common/InstituteLogo";

export default function Sidebar({ open, onClose }) {

  const { user } = useAuth();

  const {
    instituteName,
    primaryColor,
    secondaryColor,
  } = useBranding();

  const menu = navigation[user.role] || [];

  return (
    <>
      {open && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
        />
      )}

      <aside
        style={{ backgroundColor: secondaryColor }}
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col text-white transition-transform duration-300 lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >

        <div className="flex min-h-20 items-center justify-between gap-2 border-b border-white/10 px-4 py-4">

          <div className="flex min-w-0 items-center gap-3">

            <InstituteLogo size={44} />

            <span className="break-words text-base font-bold leading-tight">
              {instituteName}
            </span>

          </div>

          <button
            aria-label="Close menu"
            onClick={onClose}
            className="shrink-0 lg:hidden"
          >
            <X size={22} />
          </button>

        </div>

        <div className="px-6 py-5">

          <p className="text-xs font-semibold uppercase tracking-widest text-slate-400">
            {user.role} Portal
          </p>

        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-5">

          {menu.map((item) => (

            <NavLink
              key={item.path}
              to={`/${user.role}/${item.path}`}
              onClick={onClose}
              style={({ isActive }) => ({
                backgroundColor: isActive
                  ? primaryColor
                  : undefined,
              })}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? "text-white"
                    : "text-slate-400 hover:bg-white/10 hover:text-white"
                }`
              }
            >

              <item.icon size={19} />

              {item.name}

            </NavLink>

          ))}

        </nav>

        <div className="border-t border-white/10 p-5">

          <p className="text-xs text-slate-400">
            Powered by EduTrack v1.0
          </p>

          <p className="mt-1 text-xs text-slate-500">
            Institute Management System
          </p>

        </div>

      </aside>

    </>
  );
}