import { KeyRound } from 'lucide-react'

import { useAuth } from '../../hooks/useAuth'

import { changePassword } from '../../api/auth'

import PasswordForm from '../../components/common/PasswordForm'


export default function ChangePassword() {

  const { user } = useAuth()


  function handleSuccess() {

    window.location.replace('/login')

  }


  return (

    <div className="mx-auto w-full max-w-xl space-y-6 p-4 sm:p-6">

      <div>

        <h1 className="text-2xl font-bold text-slate-900">

          Change Password

        </h1>

        <p className="mt-2 text-sm text-slate-500">

          Manage your EduTrack account security.

        </p>

      </div>


      {user?.must_change_password && (

        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">

          Your password was reset by the administrator.

          You must create a new password before accessing
          your portal.

        </div>

      )}


      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">

        <div className="mb-6 flex items-center gap-3">

          <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

            <KeyRound size={24} />

          </div>

          <div>

            <h2 className="font-bold text-slate-900">

              Account Security

            </h2>

            <p className="text-sm text-slate-500">

              {user?.username}

            </p>

          </div>

        </div>


        <PasswordForm
          onSubmit={changePassword}
          onSuccess={handleSuccess}
        />

      </section>


      <p className="text-center text-sm text-slate-500">

        You will need to log in again after changing
        your password.

      </p>

    </div>

  )

}