import { useState, useEffect } from 'react'

import {
  Link,
  useParams,
  useNavigate,
} from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  ArrowLeft,
  Save,
  Upload,
  ImagePlus,
  X,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getCourse,
  createCourse,
  updateCourse,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import FormField from '../../components/common/FormField'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'

import { getApiError } from '../../utils/apiError'


const INITIAL_FORM = {
  course_code: '',
  course_name: '',
  description: '',
  duration_months: '',
  course_fee: '',
}


export default function CourseForm() {

  const { id } = useParams()

  const courseQuery = useQuery({
    queryKey: ['course', id],
    queryFn: () => getCourse(id),
    enabled: Boolean(id),
    refetchOnWindowFocus: false,
  })

  if (id && !courseQuery.data) {
    if (courseQuery.isError) {
      return <ErrorState title="Unable to load course" message={getApiError(courseQuery.error)} onRetry={courseQuery.refetch} />
    }
    return <LoadingState message="Loading course details..." />
  }

  return <CourseEditor key={id || 'new'} id={id} course={courseQuery.data} />
}

function CourseEditor({ id, course }) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isEdit = Boolean(id)
  const [form, setForm] = useState(() => course ? {
    course_code: course.course_code || '',
    course_name: course.course_name || '',
    description: course.description || '',
    duration_months: course.duration_months ?? '',
    course_fee: course.course_fee ?? '',
  } : { ...INITIAL_FORM })
  const [errors, setErrors] = useState({})
  const [poster, setPoster] = useState(null)
  const [preview, setPreview] = useState('')
  const existingPoster = course?.poster_url || ''

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview)
    }
  }, [preview])


  // Handle Input Changes

  function handleChange(event) {

    const { name, value } = event.target

    setForm((previous) => ({

      ...previous,

      [name]: value,

    }))

    setErrors((previous) => ({

      ...previous,

      [name]: '',

    }))

  }


  // Handle Poster Selection

  function handlePosterChange(event) {

    const file = event.target.files?.[0]

    if (!file) return

    const allowedTypes = [

      'image/jpeg',

      'image/png',

      'image/webp',

    ]

    if (!allowedTypes.includes(file.type)) {

      toast.error(
        'Only JPG, JPEG, PNG and WEBP images are allowed.'
      )

      event.target.value = ''

      return

    }

    if (file.size > 5 * 1024 * 1024) {

      toast.error(
        'Poster size cannot exceed 5 MB.'
      )

      event.target.value = ''

      return

    }

    setPoster(file)
    setPreview(URL.createObjectURL(file))

    setErrors((previous) => ({

      ...previous,

      poster: '',

    }))

    event.target.value = ''

  }


  // Remove Selected Poster

  function removeSelectedPoster() {

    setPoster(null)
    setPreview('')

    setErrors((previous) => ({

      ...previous,

      poster: '',

    }))

  }


  // Client-Side Validation

  function validateForm() {

    const newErrors = {}

    if (!form.course_code.trim()) {

      newErrors.course_code =
        'Course code is required.'

    } else if (form.course_code.trim().length > 20) {

      newErrors.course_code =
        'Course code cannot exceed 20 characters.'

    }

    if (!form.course_name.trim()) {

      newErrors.course_name =
        'Course name is required.'

    } else if (form.course_name.trim().length > 150) {

      newErrors.course_name =
        'Course name cannot exceed 150 characters.'

    }

    const duration = Number(form.duration_months)

    if (
      !form.duration_months ||
      !Number.isInteger(duration) ||
      duration <= 0
    ) {

      newErrors.duration_months =
        'Enter a valid duration in months.'

    }

    const fee = Number(form.course_fee)

    if (
      String(form.course_fee).trim() === '' ||
      !Number.isFinite(fee) ||
      fee < 0
    ) {

      newErrors.course_fee =
        'Enter a valid course fee.'

    }

    setErrors(newErrors)

    return Object.keys(newErrors).length === 0

  }


  // Save Course

  const saveMutation = useMutation({

    mutationFn: (data) => {

      return isEdit

        ? updateCourse(id, data)

        : createCourse(data)

    },

    onSuccess: (response) => {

      toast.success(response.message)

      queryClient.invalidateQueries({

        queryKey: ['courses'],

      })

      queryClient.invalidateQueries({

        queryKey: ['course'],

      })

      queryClient.invalidateQueries({

        queryKey: ['dashboard'],

      })

      navigate('/admin/courses')

    },

    onError: (error) => {

      const responseData = error.response?.data

      if (
        responseData &&
        typeof responseData === 'object'
      ) {

        const fieldErrors = {}

        Object.keys(responseData).forEach((key) => {

          if (Array.isArray(responseData[key])) {

            fieldErrors[key] =
              responseData[key].join(' ')

          } else if (
            typeof responseData[key] === 'string'
          ) {

            fieldErrors[key] = responseData[key]

          }

        })

        setErrors(fieldErrors)

      }

      toast.error(getApiError(error))

    },

  })


  // Submit Form

  function handleSubmit(event) {

    event.preventDefault()

    if (saveMutation.isPending) return

    if (!validateForm()) return

    const data = new FormData()

    data.append(
      'course_code',
      form.course_code.trim().toUpperCase()
    )

    data.append(
      'course_name',
      form.course_name.trim()
    )

    data.append(
      'description',
      form.description.trim()
    )

    data.append(
      'duration_months',
      form.duration_months
    )

    data.append(
      'course_fee',
      form.course_fee
    )

    if (poster) {

      data.append('poster', poster)

    }

    saveMutation.mutate(data)

  }


  const displayedPoster = preview || existingPoster


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader

        title={isEdit ? 'Edit Course' : 'Add Course'}

        description={
          isEdit
            ? 'Update course information and poster.'
            : 'Create a new course for your institute.'
        }

      >

        <Link

          to="/admin/courses"

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"

        >

          <ArrowLeft size={16} />

          Back to Courses

        </Link>

      </PageHeader>


      <form
        onSubmit={handleSubmit}
        className="space-y-6"
      >

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">


          {/* Course Information */}

          <div className="space-y-6 xl:col-span-2">

            <div className="rounded-xl border border-slate-200 bg-white p-6">

              <h2 className="text-lg font-semibold text-slate-900">

                Course Information

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Enter the basic details of the course.

              </p>

              <div className="mt-6 grid grid-cols-1 gap-5 md:grid-cols-2">

                <FormField

                  label="Course Code"

                  name="course_code"

                  value={form.course_code}

                  onChange={handleChange}

                  error={errors.course_code}

                  placeholder="PY001"

                  required

                  disabled={saveMutation.isPending}

                />

                <FormField

                  label="Course Name"

                  name="course_name"

                  value={form.course_name}

                  onChange={handleChange}

                  error={errors.course_name}

                  placeholder="Python Full Stack"

                  required

                  disabled={saveMutation.isPending}

                />

                <div className="md:col-span-2">

                  <FormField

                    label="Course Description"

                    name="description"

                    type="textarea"

                    value={form.description}

                    onChange={handleChange}

                    error={errors.description}

                    placeholder="Enter course description..."

                    disabled={saveMutation.isPending}

                  />

                </div>

              </div>

            </div>


            {/* Duration and Fees */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

              <h2 className="text-lg font-semibold text-slate-900">

                Duration and Fees

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Configure the standard course duration and fee.

              </p>

              <div className="mt-6 grid grid-cols-1 gap-5 md:grid-cols-2">

                <FormField

                  label="Duration (Months)"

                  name="duration_months"

                  type="number"

                  value={form.duration_months}

                  onChange={handleChange}

                  error={errors.duration_months}

                  min={1}

                  step={1}

                  placeholder="6"

                  required

                  disabled={saveMutation.isPending}

                />

                <FormField

                  label="Course Fee (₹)"

                  name="course_fee"

                  type="number"

                  value={form.course_fee}

                  onChange={handleChange}

                  error={errors.course_fee}

                  min={0}

                  step="0.01"

                  placeholder="25000"

                  required

                  disabled={saveMutation.isPending}

                />

              </div>

              <div className="mt-5 rounded-lg bg-blue-50 p-4 text-sm text-blue-700">

                The standard course fee can be customized
                for each student during enrollment.

                Changing this fee will not automatically
                modify existing student fee accounts.

              </div>

            </div>

          </div>


          {/* Course Poster */}

          <div className="space-y-6">

            <div className="rounded-xl border border-slate-200 bg-white p-6">

              <h2 className="text-lg font-semibold text-slate-900">

                Course Poster

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Upload an image for this course.

              </p>


              {/* Image Preview */}

              <div className="relative mt-5 flex h-52 items-center justify-center overflow-hidden rounded-xl border-2 border-dashed border-slate-200 bg-slate-50">

                {displayedPoster ? (

                  <img

                    src={displayedPoster}

                    alt="Course poster preview"

                    className="h-full w-full object-contain"

                  />

                ) : (

                  <div className="text-center">

                    <ImagePlus

                      size={48}

                      className="mx-auto text-slate-300"

                    />

                    <p className="mt-3 text-sm text-slate-500">

                      No poster selected

                    </p>

                  </div>

                )}

                {poster && (

                  <button

                    type="button"

                    onClick={removeSelectedPoster}

                    disabled={saveMutation.isPending}

                    aria-label="Cancel selected poster"

                    className="absolute right-2 top-2 rounded-full bg-white p-2 text-red-600 shadow"

                  >

                    <X size={16} />

                  </button>

                )}

              </div>


              {/* Upload Button */}

              <label

                className={`mt-4 flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50 ${
                  saveMutation.isPending
                    ? 'cursor-not-allowed opacity-50'
                    : 'cursor-pointer'
                }`}

              >

                <Upload size={17} />

                {displayedPoster
                  ? 'Change Poster'
                  : 'Upload Poster'}

                <input

                  type="file"

                  accept=".jpg,.jpeg,.png,.webp"

                  onChange={handlePosterChange}

                  disabled={saveMutation.isPending}

                  className="hidden"

                />

              </label>

              {poster && (

                <p className="mt-3 break-all text-xs text-green-600">

                  Selected: {poster.name}

                </p>

              )}

              {errors.poster && (

                <p className="mt-2 text-sm text-red-600">

                  {errors.poster}

                </p>

              )}

              <p className="mt-4 text-xs leading-5 text-slate-500">

                Supported formats: JPG, JPEG, PNG and WEBP.

                Maximum file size: 5 MB.

                Recommended aspect ratio: 16:9.

              </p>

            </div>


            {/* Course Status */}

            <div className="rounded-xl border border-slate-200 bg-white p-6">

              <h2 className="font-semibold text-slate-900">

                Course Status

              </h2>

              <div className="mt-4">

                <span

                  className={`rounded-full px-3 py-1 text-xs font-medium ${
                    isEdit &&
                    course?.status === 'inactive'
                      ? 'bg-red-50 text-red-700'
                      : 'bg-green-50 text-green-700'
                  }`}

                >

                  {isEdit
                    ? course?.status
                    : 'active'}

                </span>

              </div>

              <p className="mt-3 text-sm text-slate-500">

                {isEdit

                  ? 'Course status can be changed from the Course Management page.'

                  : 'New courses are automatically created as active.'}

              </p>

            </div>

          </div>

        </div>


        {/* General Validation Errors */}

        {errors.non_field_errors && (

          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">

            {errors.non_field_errors}

          </div>

        )}


        {/* Form Actions */}

        <div className="flex flex-wrap items-center justify-end gap-3 rounded-xl border border-slate-200 bg-white p-5">

          <button

            type="button"

            onClick={() => navigate('/admin/courses')}

            disabled={saveMutation.isPending}

            className="rounded-lg border border-slate-200 px-5 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"

          >

            Cancel

          </button>

          <button

            type="submit"

            disabled={saveMutation.isPending}

            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

          >

            {saveMutation.isPending ? (

              <LoaderCircle

                size={17}

                className="animate-spin"

              />

            ) : (

              <Save size={17} />

            )}

            {saveMutation.isPending

              ? 'Saving...'

              : isEdit

                ? 'Update Course'

                : 'Create Course'}

          </button>

        </div>

      </form>

    </div>

  )

}