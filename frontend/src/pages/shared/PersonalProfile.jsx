import { useQuery } from '@tanstack/react-query'

import {
  Mail,
  Phone,
  UserRound,
  GraduationCap,
  BriefcaseBusiness,
  ShieldCheck,
  RefreshCw,
  LockKeyhole,
} from 'lucide-react'

import { useAuth } from '../../context/AuthContext'

import { getStudentProfile } from '../../api/students'
import { getTrainerProfile } from '../../api/trainers'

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
        {value === null || value === undefined || value === ''
          ? '—'
          : value}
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


export default function PersonalProfile() {

  const { user } = useAuth()

  const isStudent = user?.role === 'student'
  const isTrainer = user?.role === 'trainer'

  const roleName = isStudent ? 'Student' : 'Trainer'


  // Fetch Personal Profile

  const {
    data: profile,
    error,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useQuery({

    queryKey: [
      'personal-profile',
      user?.id,
      user?.role,
    ],

    queryFn: () => {

      if (isStudent) {
        return getStudentProfile()
      }

      return getTrainerProfile()

    },

    enabled: Boolean(user && (isStudent || isTrainer)),

  })


  if (!isStudent && !isTrainer) {

    return (

      <ErrorState
        title="Access Denied"
        message="This page is available only to students and trainers."
      />

    )

  }


  if (isPending) {

    return (
      <LoadingState message="Loading your profile..." />
    )

  }


  if (isError) {

    return (

      <ErrorState
        title="Unable to load your profile"
        message={getApiError(error)}
        onRetry={() => refetch()}
      />

    )

  }


  const name = profile.full_name || profile.username

  const profileId = isStudent
    ? profile.student_id
    : profile.trainer_id


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader
        title="My Profile"
        description="View your personal and account information."
      >

        <button
          type="button"
          onClick={() => refetch()}
          disabled={isFetching}
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100 disabled:opacity-50"
        >

          <RefreshCw
            size={17}
            className={isFetching ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </PageHeader>


      {/* Profile Header */}

      <section className="rounded-2xl border border-slate-200 bg-white shadow-sm">

        <div className="h-32 rounded-t-2xl bg-slate-950" />


        <div className="px-6 pb-6">

          <div
            className={`-mt-12 flex h-24 w-24 items-center justify-center rounded-full border-4 border-white text-3xl font-bold ${
              isStudent
                ? 'bg-blue-100 text-blue-700'
                : 'bg-violet-100 text-violet-700'
            }`}
          >

            {name.charAt(0).toUpperCase()}

          </div>


          <div className="mt-4 flex flex-wrap items-center justify-between gap-4">

            <div>

              <h2 className="text-2xl font-bold text-slate-900">
                {name}
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                {roleName} ID: {profileId}
              </p>

              {isTrainer && (

                <p className="mt-2 text-sm font-medium text-blue-600">
                  {profile.specialization}
                </p>

              )}

            </div>

            <StatusBadge status={profile.status} />

          </div>


          <div className="mt-5 flex flex-wrap gap-5 text-sm text-slate-600">

            <div className="flex items-center gap-2">

              <Mail size={17} />

              {profile.email || '—'}

            </div>

            <div className="flex items-center gap-2">

              <Phone size={17} />

              {profile.phone || '—'}

            </div>

          </div>

        </div>

      </section>


      {/* Personal Information */}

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
            value={profile.first_name}
          />

          <DetailItem
            label="Last Name"
            value={profile.last_name}
          />

          <DetailItem
            label="Email Address"
            value={profile.email}
          />

          <DetailItem
            label="Phone Number"
            value={profile.phone}
          />


          {isStudent && (

            <>

              <DetailItem
                label="Date of Birth"
                value={formatDate(profile.date_of_birth)}
              />

              <DetailItem
                label="Gender"
                value={profile.gender}
              />

              <div className="sm:col-span-2">

                <DetailItem
                  label="Address"
                  value={profile.address}
                />

              </div>

            </>

          )}

        </div>

      </section>


      {/* Student Academic Information */}

      {isStudent && (

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="flex items-center gap-3">

            <GraduationCap className="text-blue-600" />

            <h2 className="text-lg font-bold text-slate-900">
              Academic Information
            </h2>

          </div>


          <div className="mt-6 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">

            <DetailItem
              label="Student ID"
              value={profile.student_id}
            />

            <DetailItem
              label="Qualification"
              value={profile.qualification}
            />

            <DetailItem
              label="Joining Date"
              value={formatDate(profile.joining_date)}
            />

          </div>

        </section>

      )}


      {/* Trainer Professional Information */}

      {isTrainer && (

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="flex items-center gap-3">

            <BriefcaseBusiness className="text-blue-600" />

            <h2 className="text-lg font-bold text-slate-900">
              Professional Information
            </h2>

          </div>


          <div className="mt-6 grid gap-6 sm:grid-cols-2 xl:grid-cols-3">

            <DetailItem
              label="Trainer ID"
              value={profile.trainer_id}
            />

            <DetailItem
              label="Specialization"
              value={profile.specialization}
            />

            <DetailItem
              label="Experience"
              value={
                profile.experience != null
                  ? `${profile.experience} years`
                  : '—'
              }
            />

            <DetailItem
              label="Joining Date"
              value={formatDate(profile.joining_date)}
            />

          </div>

        </section>

      )}


      {/* Login Account */}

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
            value={profile.username}
          />

          <DetailItem
            label="Account Role"
            value={roleName}
          />

          <div>

            <p className="mb-2 text-sm text-slate-500">
              Account Status
            </p>

            <StatusBadge
              status={profile.is_active ? 'active' : 'inactive'}
            />

          </div>

        </div>

      </section>


      {/* Read Only Information */}

      <div className="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50 p-4">

        <LockKeyhole
          size={20}
          className="mt-0.5 shrink-0 text-blue-600"
        />

        <div>

          <p className="font-semibold text-blue-800">
            Profile Information
          </p>

          <p className="mt-1 text-sm text-blue-700">
            Your profile is managed by the institute administrator.
            Please contact the administrator if any information
            needs to be updated.
          </p>

        </div>

      </div>

    </div>

  )

}