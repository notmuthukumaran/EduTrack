import { useState } from 'react'

import {
  Link,
  useNavigate,
  useParams,
} from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  ArrowLeft,
  Save,
  Eye,
  EyeOff,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getTrainer,
  createTrainer,
  updateTrainer,
} from '../../api/trainers'

import { getApiError } from '../../utils/apiError'

import PageHeader from '../../components/common/PageHeader'
import FormField from '../../components/common/FormField'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const initialValues = {

  trainer_id: '',
  username: '',
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  phone: '',
  date_of_birth: '',
  gender: '',
  address: '',
  qualification: '',
  specialization: '',
  experience: '',
  joining_date: '',

}


function TrainerFormContent({ trainer, isEdit }) {

  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const [form, setForm] = useState(() => {

    const values = { ...initialValues }

    if (trainer) {

      Object.keys(initialValues).forEach((key) => {

        if (key !== 'password') {
          values[key] = trainer[key] ?? ''
        }

      })

    }

    return values

  })


  const [errors, setErrors] = useState({})
  const [generalError, setGeneralError] = useState('')
  const [showPassword, setShowPassword] = useState(false)


  function handleChange(event) {

    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))

    setErrors((previous) => ({
      ...previous,
      [name]: undefined,
    }))

    setGeneralError('')

  }


  const mutation = useMutation({

    mutationFn: (payload) => {

      if (isEdit) {
        return updateTrainer(trainer.id, payload)
      }

      return createTrainer(payload)

    },

    onSuccess: async (response) => {

      toast.success(
        response.message || 'Trainer saved successfully.'
      )

      await Promise.all([

        queryClient.invalidateQueries({
          queryKey: ['trainers'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['trainer'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['dashboard'],
        }),

      ])

      navigate('/admin/trainers')

    },

    onError: (error) => {

      const responseData = error.response?.data

      if (
        error.response?.status === 400 &&
        responseData &&
        typeof responseData === 'object'
      ) {

        setErrors(responseData)

        setGeneralError(
          responseData.non_field_errors?.join?.(' ') ||
          responseData.message ||
          'Please check the highlighted fields.'
        )

      } else {

        setGeneralError(getApiError(error))

      }

      toast.error('Unable to save trainer.')

    },

  })


  function handleSubmit(event) {

    event.preventDefault()

    if (mutation.isPending) return

    setErrors({})
    setGeneralError('')

    const payload = {

      ...form,

      experience: Number(form.experience),

    }

    if (isEdit) {
      delete payload.password
    }

    mutation.mutate(payload)

  }


  function fieldProps(name) {

    return {

      name,
      value: form[name],
      onChange: handleChange,
      error: errors[name],
      disabled: mutation.isPending,

    }

  }


  return (

    <div className="space-y-6">

      <PageHeader

        title={isEdit ? 'Edit Trainer' : 'Add Trainer'}

        description={
          isEdit
            ? 'Update trainer and account information.'
            : 'Create a trainer profile and login account.'
        }

      >

        <Link
          to="/admin/trainers"
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100"
        >

          <ArrowLeft size={17} />

          Back to Trainers

        </Link>

      </PageHeader>


      {generalError && (

        <div
          role="alert"
          className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
        >
          {generalError}
        </div>

      )}


      <form
        onSubmit={handleSubmit}
        className="space-y-6"
      >

        {/* Personal Information */}

        <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-6 shadow-sm">

          <h2 className="text-lg font-bold text-slate-900">
            Personal Information
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Enter the trainer's personal details.
          </p>


          <div className="mt-6 grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            <FormField
              label="Trainer ID"
              placeholder="TR001"
              required
              {...fieldProps('trainer_id')}
            />

            <FormField
              label="First Name"
              placeholder="Enter first name"
              required
              {...fieldProps('first_name')}
            />

            <FormField
              label="Last Name"
              placeholder="Enter last name"
              {...fieldProps('last_name')}
            />

            <FormField
              label="Email Address"
              type="email"
              placeholder="trainer@example.com"
              required
              {...fieldProps('email')}
            />

            <FormField
              label="Phone Number"
              type="tel"
              placeholder="Enter phone number"
              required
              {...fieldProps('phone')}
            />

            <FormField
              label="Date of Birth"
              type="date"
              required
              {...fieldProps('date_of_birth')}
            />

            <div>
              <label htmlFor="trainer-gender" className="mb-2 block text-sm font-medium text-slate-700">
                Gender <span className="text-red-500">*</span>
              </label>
              <select
                id="trainer-gender"
                required
                name="gender"
                value={form.gender}
                onChange={handleChange}
                disabled={mutation.isPending}
                aria-invalid={Boolean(errors.gender)}
                className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm disabled:opacity-50"
              >
                <option value="">Select gender</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
              {errors.gender && (
                <p className="mt-1 text-sm text-red-600">{errors.gender}</p>
              )}
            </div>

            <div className="md:col-span-2">
              <label htmlFor="trainer-address" className="mb-2 block text-sm font-medium text-slate-700">
                Address <span className="text-red-500">*</span>
              </label>
              <textarea
                id="trainer-address"
                name="address"
                value={form.address}
                onChange={handleChange}
                disabled={mutation.isPending}
                aria-invalid={Boolean(errors.address)}
                rows={3}
                placeholder="Enter address"
                required
                className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm disabled:opacity-50"
              />
              {errors.address && (
                <p className="mt-1 text-sm text-red-600">{errors.address}</p>
              )}
            </div>

          </div>

        </section>


        {/* Professional Information */}

        <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-6 shadow-sm">

          <h2 className="text-lg font-bold text-slate-900">
            Professional Information
          </h2>

          <div className="mt-6 grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            <FormField
              label="Qualification"
              placeholder="B.E. Computer Science"
              maxLength={100}
              required
              {...fieldProps('qualification')}
            />

            <FormField
              label="Specialization"
              placeholder="Python Full Stack"
              required
              {...fieldProps('specialization')}
            />

            <FormField
              label="Experience (Years)"
              type="number"
              min={0}
              max={60}
              step={1}
              placeholder="Enter years of experience"
              required
              {...fieldProps('experience')}
            />

            <FormField
              label="Joining Date"
              type="date"
              required
              {...fieldProps('joining_date')}
            />

          </div>

        </section>


        {/* Login Account */}

        <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-6 shadow-sm">

          <h2 className="text-lg font-bold text-slate-900">
            Login Account
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Credentials used to access the Trainer Portal.
          </p>


          <div className="mt-6 grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            <FormField
              label="Username"
              placeholder="Enter username"
              autoComplete="off"
              required
              {...fieldProps('username')}
            />


            {!isEdit && (

              <div>

                <FormField

                  label="Password"

                  type={showPassword ? 'text' : 'password'}

                  placeholder="Create a strong password"

                  autoComplete="new-password"

                  required

                  {...fieldProps('password')}

                />

                <button
                  type="button"
                  onClick={() =>
                    setShowPassword((previous) => !previous)
                  }
                  className="mt-2 flex items-center gap-2 text-xs font-medium text-blue-600"
                >

                  {showPassword
                    ? <EyeOff size={16} />
                    : <Eye size={16} />}

                  {showPassword
                    ? 'Hide Password'
                    : 'Show Password'}

                </button>

              </div>

            )}

          </div>


          {isEdit && (
            <div className="mt-4">
              <Link
                to={`/admin/trainers/${trainer.id}/reset-password`}
                className="inline-flex rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-sm font-semibold text-blue-700 hover:bg-blue-100"
              >
                Reset Password
              </Link>
            </div>
          )}

        </section>


        {/* Form Actions */}

        <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:justify-end">

          <button
            type="button"
            disabled={mutation.isPending}
            onClick={() => navigate('/admin/trainers')}
            className="rounded-xl border border-slate-300 bg-white px-6 py-3 text-sm font-medium text-slate-700 disabled:opacity-50"
          >
            Cancel
          </button>


          <button
            type="submit"
            disabled={mutation.isPending}
            className="flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
          >

            {mutation.isPending

              ? <LoaderCircle size={18} className="animate-spin" />

              : <Save size={18} />

            }

            {mutation.isPending

              ? 'Saving...'

              : isEdit
                ? 'Update Trainer'
                : 'Create Trainer'

            }

          </button>

        </div>

      </form>

    </div>

  )

}


export default function TrainerForm() {

  const { id } = useParams()

  const isEdit = Boolean(id)

  const {
    data,
    error,
    isPending,
    isError,
    refetch,
  } = useQuery({

    queryKey: ['trainer', id],

    queryFn: () => getTrainer(id),

    enabled: isEdit,

  })


  if (isEdit && isPending) {

    return (
      <LoadingState message="Loading trainer details..." />
    )

  }


  if (isEdit && isError) {

    return (

      <ErrorState
        title="Unable to load trainer"
        message={getApiError(error)}
        onRetry={() => refetch()}
      />

    )

  }


  return (

    <TrainerFormContent

      key={id || 'new'}

      trainer={data}

      isEdit={isEdit}

    />

  )

}