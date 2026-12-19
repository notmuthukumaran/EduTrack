import {
  Link,
  useParams,
  useNavigate,
} from 'react-router-dom'

import { useQuery } from '@tanstack/react-query'

import { ArrowLeft } from 'lucide-react'

import {
  resetStudentPassword,
  resetTrainerPassword,
} from '../../api/auth'

import { getStudent } from '../../api/students'
import { getTrainer } from '../../api/trainers'

import { getApiError } from '../../utils/apiError'

import PasswordForm from '../../components/common/PasswordForm'
import PageHeader from '../../components/common/PageHeader'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


export default function ResetPassword({ role }) {

  const { id } = useParams()

  const navigate = useNavigate()

  const isStudent = role === 'student'

  const moduleName = isStudent
    ? 'students'
    : 'trainers'

  const backPath = `/admin/${moduleName}/${id}/edit`


  const {
    data: profile,
    isPending,
    isError,
    error,
    refetch,
  } = useQuery({

    queryKey: [role, id],

    queryFn: () => isStudent
      ? getStudent(id)
      : getTrainer(id),

  })


  if (isPending) {

    return <LoadingState message="Loading account..." />

  }


  if (isError) {

    return (

      <ErrorState
        title="Unable to load account"
        message={getApiError(error)}
        onRetry={refetch}
      />

    )

  }


  async function handleReset(payload) {

    return isStudent
      ? resetStudentPassword(id, payload)
      : resetTrainerPassword(id, payload)

  }


  return (

    <div className="mx-auto max-w-xl space-y-6">

      <PageHeader
        title="Reset Password"
        description={`Reset the ${role}'s login password.`}
      >

        <Link
          to={backPath}
          className="flex items-center gap-2 rounded-xl border px-4 py-2 text-sm"
        >

          <ArrowLeft size={17} />

          Back

        </Link>

      </PageHeader>


      <section className="rounded-2xl border bg-white p-5 shadow-sm">

        <div className="mb-6 rounded-xl bg-slate-50 p-4">

          <p className="font-semibold">

            {profile.full_name || profile.username}

          </p>

          <p className="text-sm text-slate-500">

            Username: {profile.username}

          </p>

        </div>


        <PasswordForm
          isReset
          onSubmit={handleReset}
          onSuccess={() => navigate(backPath)}
        />

      </section>

    </div>

  )

}