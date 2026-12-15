import { Link, useParams } from 'react-router-dom'

import { useQuery } from '@tanstack/react-query'

import {
  ArrowLeft,
  Pencil,
  Mail,
  Phone,
  UserRound,
  GraduationCap,
  ShieldCheck,
} from 'lucide-react'

import { getStudent } from '../../api/students'

import { getApiError } from '../../utils/apiError'

import PageHeader from '../../components/common/PageHeader'
import StatusBadge from '../../components/common/StatusBadge'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


function DetailItem({ label, value }) {

  return (

    <div>

      <p className="text-sm text-slate-500">

        {label}

      </p>

      <p className="mt-1 break-words font-medium text-slate-800">

        {value ?? '—'}

      </p>

    </div>

  )

}


function formatDate(value) {

  if (!value) return '—'

  return new Date(
    `${value}T00:00:00`
  ).toLocaleDateString('en-IN', {

    day: 'numeric',
    month: 'short',
    year: 'numeric',

  })

}


export default function StudentDetail() {

  const { id } = useParams()


  const {
    data: student,
    error,
    isPending,
    isError,
    refetch,
  } = useQuery({

    queryKey: ['student', id],

    queryFn: () => getStudent(id),

  })


  if (isPending) {

    return (
      <LoadingState message="Loading student profile..." />
    )

  }


  if (isError) {

    return (

      <ErrorState

        title="Unable to load student profile"

        message={getApiError(error)}

        onRetry={() => refetch()}

      />

    )

  }


  const name = student.full_name || student.username


  return (

    <div className="space-y-6">

      <PageHeader
        title="Student Profile"
        description="View student information and account details."
      >

        <Link
          to="/admin/students"
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600"
        >

          <ArrowLeft size={17} />

          Back

        </Link>


        <Link
          to={`/admin/students/${id}/edit`}
          className="flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
        >

          <Pencil size={17} />

          Edit Student

        </Link>

      </PageHeader>


      {/* Profile Header */}

      <section className="rounded-2xl border border-slate-200 bg-white shadow-sm">

        <div className="h-28 rounded-t-2xl bg-slate-950" />


        <div className="px-6 pb-6">

          <div className="-mt-12 flex h-24 w-24 items-center justify-center rounded-full border-4 border-white bg-blue-100 text-3xl font-bold text-blue-700">

            {name.charAt(0).toUpperCase()}

          </div>


          <div className="mt-4 flex flex-wrap items-center justify-between gap-4">

            <div>

              <h2 className="text-2xl font-bold text-slate-900">

                {name}

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Student ID: {student.student_id}

              </p>

            </div>

            <StatusBadge status={student.status} />

          </div>


          <div className="mt-5 flex flex-wrap gap-5 text-sm text-slate-600">

            <div className="flex items-center gap-2">

              <Mail size={17} />

              {student.email || '—'}

            </div>


            <div className="flex items-center gap-2">

              <Phone size={17} />

              {student.phone || '—'}

            </div>

          </div>

        </div>

      </section>


      {/* Personal Details */}

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="flex items-center gap-3">

          <UserRound className="text-blue-600" />

          <h2 className="text-lg font-bold text-slate-900">

            Personal Information

          </h2>

        </div>


        <div className="mt-6 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">

          <DetailItem
            label="First Name"
            value={student.first_name}
          />

          <DetailItem
            label="Last Name"
            value={student.last_name || '—'}
          />

          <DetailItem
            label="Date of Birth"
            value={formatDate(student.date_of_birth)}
          />

          <DetailItem
            label="Gender"
            value={student.gender}
          />

          <DetailItem
            label="Email"
            value={student.email}
          />

          <DetailItem
            label="Phone"
            value={student.phone}
          />

          <div className="sm:col-span-2">

            <DetailItem
              label="Address"
              value={student.address}
            />

          </div>

        </div>

      </section>


      {/* Academic Details */}

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="flex items-center gap-3">

          <GraduationCap className="text-blue-600" />

          <h2 className="text-lg font-bold text-slate-900">

            Academic Information

          </h2>

        </div>


        <div className="mt-6 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">

          <DetailItem
            label="Qualification"
            value={student.qualification}
          />

          <DetailItem
            label="Joining Date"
            value={formatDate(student.joining_date)}
          />

          <DetailItem
            label="Student ID"
            value={student.student_id}
          />

        </div>

      </section>


      {/* Account Details */}

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="flex items-center gap-3">

          <ShieldCheck className="text-blue-600" />

          <h2 className="text-lg font-bold text-slate-900">

            Login Account

          </h2>

        </div>


        <div className="mt-6 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">

          <DetailItem
            label="Username"
            value={student.username}
          />

          <DetailItem
            label="Account Role"
            value="Student"
          />

          <div>

            <p className="mb-2 text-sm text-slate-500">

              Login Access

            </p>

            <StatusBadge
              status={student.is_active ? 'active' : 'inactive'}
            />

          </div>

        </div>

      </section>

    </div>

  )

}