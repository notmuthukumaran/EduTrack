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
  getStudent,
  createStudent,
  updateStudent,
} from '../../api/students'

import { getApiError } from '../../utils/apiError'

import PageHeader from '../../components/common/PageHeader'
import FormField from '../../components/common/FormField'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'


const initialValues = {
  student_id: '',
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
  joining_date: '',
}


const genderOptions = [
  { value: 'male', label: 'Male' },
  { value: 'female', label: 'Female' },
  { value: 'other', label: 'Other' },
]


function StudentFormContent({ student, isEdit }) {

  const navigate = useNavigate()

  const queryClient = useQueryClient()

  const [form, setForm] = useState(() => {

    const values = { ...initialValues }

    if (student) {

      Object.keys(initialValues).forEach((key) => {

        if (key !== 'password') {

          values[key] = student[key] ?? ''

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

        return updateStudent(student.id, payload)

      }

      return createStudent(payload)

    },

    onSuccess: async (response) => {

      toast.success(
        response.message || 'Student saved successfully.'
      )

      await Promise.all([

        queryClient.invalidateQueries({
          queryKey: ['students'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['student'],
        }),

        queryClient.invalidateQueries({
          queryKey: ['dashboard'],
        }),

      ])

      navigate('/admin/students')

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

      toast.error('Unable to save student.')

    },

  })


  function handleSubmit(event) {

    event.preventDefault()

    if (mutation.isPending) return

    setErrors({})
    setGeneralError('')

    const payload = { ...form }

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

        title={isEdit ? 'Edit Student' : 'Add Student'}

        description={
          isEdit
            ? 'Update student and account information.'
            : 'Create a student profile and login account.'
        }

      >

        <Link
          to="/admin/students"
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-100"
        >

          <ArrowLeft size={17} />

          Back to Students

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

            Enter the student's personal details.

          </p>


          <div className="mt-6 grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            <FormField
              label="Student ID"
              placeholder="STU001"
              required
              {...fieldProps('student_id')}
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
              placeholder="student@example.com"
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

            <FormField
              label="Gender"
              type="select"
              options={genderOptions}
              required
              {...fieldProps('gender')}
            />

            <div className="md:col-span-2">

              <FormField
                label="Address"
                type="textarea"
                placeholder="Enter complete address"
                required
                {...fieldProps('address')}
              />

            </div>

          </div>

        </section>


        {/* Academic Information */}

        <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-6 shadow-sm">

          <h2 className="text-lg font-bold text-slate-900">

            Academic Information

          </h2>

          <div className="mt-6 grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            <FormField
              label="Qualification"
              placeholder="B.Tech, B.Sc, Diploma..."
              required
              {...fieldProps('qualification')}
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

            Credentials used to access the Student Portal.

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

                  onClick={() => setShowPassword(!showPassword)}

                  className="mt-2 flex items-center gap-2 text-xs font-medium text-blue-600"

                >

                  {showPassword
                    ? <EyeOff size={16} />
                    : <Eye size={16} />
                  }

                  {showPassword
                    ? 'Hide Password'
                    : 'Show Password'
                  }

                </button>

              </div>

            )}

          </div>


          {!isEdit && (

            <p className="mt-4 rounded-lg bg-blue-50 p-3 text-sm text-blue-700">

              A student login account will be automatically created
              when you save this form.

            </p>

          )}


          {isEdit && (

  <div className="mt-5 space-y-3">

    <p className="text-sm text-slate-500">

      The existing password is protected.

    </p>

    <Link
      to={`/admin/students/${student.id}/reset-password`}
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
            onClick={() => navigate('/admin/students')}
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
                ? 'Update Student'
                : 'Create Student'

            }

          </button>

        </div>

      </form>

    </div>

  )

}


export default function StudentForm() {

  const { id } = useParams()

  const isEdit = Boolean(id)

  const {
    data,
    error,
    isPending,
    isError,
    refetch,
  } = useQuery({

    queryKey: ['student', id],

    queryFn: () => getStudent(id),

    enabled: isEdit,

  })


  if (isEdit && isPending) {

    return (
      <LoadingState message="Loading student details..." />
    )

  }


  if (isEdit && isError) {

    return (

      <ErrorState

        title="Unable to load student"

        message={getApiError(error)}

        onRetry={() => refetch()}

      />

    )

  }


  return (

    <StudentFormContent

      key={id || 'new'}

      student={data}

      isEdit={isEdit}

    />

  )

}