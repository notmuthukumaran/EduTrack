import { useState } from 'react'

import { Link, useParams } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  ArrowLeft,
  Plus,
  Pencil,
  Save,
  X,
  ListChecks,
  RefreshCw,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  getCourseTopics,
  createCourseTopic,
  updateCourseTopic,
} from '../../api/courses'

import PageHeader from '../../components/common/PageHeader'
import FormField from '../../components/common/FormField'
import LoadingState from '../../components/common/LoadingState'
import ErrorState from '../../components/common/ErrorState'

import { getApiError } from '../../utils/apiError'


const INITIAL_FORM = {
  topic_name: '',
  description: '',
  order: 1,
}


export default function CourseTopics() {

  const { id } = useParams()

  const queryClient = useQueryClient()

  const [showForm, setShowForm] = useState(false)

  const [editingTopic, setEditingTopic] =
    useState(null)

  const [form, setForm] = useState(INITIAL_FORM)

  const [errors, setErrors] = useState({})


  // Fetch Course Topics

  const topicsQuery = useQuery({

    queryKey: ['course-topics', id],

    queryFn: () => getCourseTopics(id),

  })


  const course = topicsQuery.data?.course

  const topics = topicsQuery.data?.topics || []


  // Open Add Topic Form

  function openAddForm() {

    const nextOrder = topics.length

      ? Math.max(
          ...topics.map((topic) => Number(topic.order))
        ) + 1

      : 1

    setEditingTopic(null)

    setForm({
      ...INITIAL_FORM,
      order: nextOrder,
    })

    setErrors({})

    setShowForm(true)

  }


  // Open Edit Topic Form

  function openEditForm(topic) {

    setEditingTopic(topic)

    setForm({

      topic_name: topic.topic_name,

      description: topic.description || '',

      order: topic.order,

    })

    setErrors({})

    setShowForm(true)

  }


  // Close Form

  function closeForm() {

    setShowForm(false)

    setEditingTopic(null)

    setForm(INITIAL_FORM)

    setErrors({})

  }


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


  // Validate Form

  function validateForm() {

    const newErrors = {}

    if (!form.topic_name.trim()) {

      newErrors.topic_name =
        'Topic name is required.'

    } else if (form.topic_name.trim().length > 150) {

      newErrors.topic_name =
        'Topic name cannot exceed 150 characters.'

    }

    const order = Number(form.order)

    if (!Number.isInteger(order) || order < 1) {

      newErrors.order =
        'Order must be a positive whole number.'

    }

    setErrors(newErrors)

    return Object.keys(newErrors).length === 0

  }


  // Save Topic

  const saveMutation = useMutation({

    mutationFn: (data) => {

      return editingTopic

        ? updateCourseTopic(
            id,
            editingTopic.id,
            data
          )

        : createCourseTopic(id, data)

    },

    onSuccess: (response) => {

      toast.success(
        response.message || 'Topic saved successfully.'
      )

      queryClient.invalidateQueries({

        queryKey: ['course-topics', id],

      })

      queryClient.invalidateQueries({

        queryKey: ['course-syllabus', id],

      })

      queryClient.invalidateQueries({

        queryKey: ['dashboard'],

      })

      closeForm()

    },

    onError: (error) => {

      const responseData = error.response?.data

      const fieldErrors = {}

      if (
        responseData &&
        typeof responseData === 'object'
      ) {

        Object.entries(responseData).forEach(
          ([key, value]) => {

            if (Array.isArray(value)) {

              fieldErrors[key] = value.join(' ')

            } else if (typeof value === 'string') {

              fieldErrors[key] = value

            }

          }
        )

      }

      setErrors(fieldErrors)

      toast.error(getApiError(error))

    },

  })


  // Submit Form

  function handleSubmit(event) {

    event.preventDefault()

    if (saveMutation.isPending) return

    if (!validateForm()) return

    saveMutation.mutate({

      topic_name: form.topic_name.trim(),

      description: form.description.trim(),

      order: Number(form.order),

    })

  }


  // Loading State

  if (topicsQuery.isLoading) {

    return (

      <LoadingState message="Loading course syllabus..." />

    )

  }


  // Error State

  if (topicsQuery.isError) {

    return (

      <ErrorState

        title="Unable to load syllabus"

        message={getApiError(topicsQuery.error)}

        onRetry={topicsQuery.refetch}

      />

    )

  }


  return (

    <div className="space-y-6">

      {/* Page Header */}

      <PageHeader

        title="Course Syllabus"

        description={`Manage syllabus topics for ${course?.course_name || 'this course'}.`}

      >

        <Link

          to={`/admin/courses/${id}`}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"

        >

          <ArrowLeft size={16} />

          Back to Course

        </Link>

        <button

          type="button"

          onClick={() => topicsQuery.refetch()}

          disabled={topicsQuery.isFetching}

          className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"

        >

          <RefreshCw

            size={16}

            className={
              topicsQuery.isFetching
                ? 'animate-spin'
                : ''
            }

          />

          Refresh

        </button>

        <button

          type="button"

          onClick={openAddForm}

          disabled={saveMutation.isPending}

          className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

        >

          <Plus size={18} />

          Add Topic

        </button>

      </PageHeader>


      {/* Syllabus Summary */}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <div className="flex items-center gap-4">

            <div className="rounded-xl bg-blue-50 p-3 text-blue-600">

              <ListChecks size={26} />

            </div>

            <div>

              <p className="text-sm text-slate-500">

                Total Topics

              </p>

              <h2 className="text-2xl font-bold text-slate-900">

                {topicsQuery.data?.total_topics ?? topics.length}

              </h2>

            </div>

          </div>

        </div>


        <div className="rounded-xl border border-slate-200 bg-white p-5">

          <p className="text-sm text-slate-500">

            Course

          </p>

          <h2 className="mt-2 text-lg font-semibold text-slate-900">

            {course?.course_name}

          </h2>

          <p className="mt-1 text-xs font-medium text-blue-600">

            {course?.course_code}

          </p>

        </div>

      </div>


      {/* Add and Edit Topic Form */}

      {showForm && (

        <div className="rounded-xl border border-blue-200 bg-white p-6">

          <div className="flex items-center justify-between">

            <div>

              <h2 className="text-lg font-semibold text-slate-900">

                {editingTopic ? 'Edit Topic' : 'Add New Topic'}

              </h2>

              <p className="mt-1 text-sm text-slate-500">

                Configure the topic information and syllabus order.

              </p>

            </div>

            <button

              type="button"

              onClick={closeForm}

              disabled={saveMutation.isPending}

              aria-label="Close topic form"

              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"

            >

              <X size={20} />

            </button>

          </div>


          <form

            onSubmit={handleSubmit}

            className="mt-6 space-y-5"

          >

            <div className="grid grid-cols-1 gap-5 md:grid-cols-3">

              <div className="md:col-span-2">

                <FormField

                  label="Topic Name"

                  name="topic_name"

                  value={form.topic_name}

                  onChange={handleChange}

                  error={errors.topic_name}

                  placeholder="Python Fundamentals"

                  required

                  disabled={saveMutation.isPending}

                />

              </div>


              <FormField

                label="Syllabus Order"

                name="order"

                type="number"

                value={form.order}

                onChange={handleChange}

                error={errors.order}

                min={1}

                step={1}

                required

                disabled={saveMutation.isPending}

              />

            </div>


            <FormField

              label="Topic Description"

              name="description"

              type="textarea"

              value={form.description}

              onChange={handleChange}

              error={errors.description}

              placeholder="Enter the concepts covered in this topic..."

              disabled={saveMutation.isPending}

            />


            {errors.non_field_errors && (

              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-600">

                {errors.non_field_errors}

              </div>

            )}


            <div className="flex justify-end gap-3">

              <button

                type="button"

                onClick={closeForm}

                disabled={saveMutation.isPending}

                className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"

              >

                Cancel

              </button>

              <button

                type="submit"

                disabled={saveMutation.isPending}

                className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"

              >

                {saveMutation.isPending ? (

                  <LoaderCircle

                    size={16}

                    className="animate-spin"

                  />

                ) : (

                  <Save size={16} />

                )}

                {saveMutation.isPending

                  ? 'Saving...'

                  : editingTopic

                    ? 'Update Topic'

                    : 'Save Topic'}

              </button>

            </div>

          </form>

        </div>

      )}


      {/* Syllabus Topic List */}

      <div className="rounded-xl border border-slate-200 bg-white p-6">

        <h2 className="font-semibold text-slate-900">

          Syllabus Topics

        </h2>

        <p className="mt-1 text-sm text-slate-500">

          Topics are displayed according to their syllabus order.

        </p>


        {topics.length === 0 ? (

          <div className="py-14 text-center">

            <ListChecks

              size={48}

              className="mx-auto text-slate-300"

            />

            <h3 className="mt-4 font-semibold text-slate-800">

              No topics added yet

            </h3>

            <p className="mt-2 text-sm text-slate-500">

              Add your first topic to build the course syllabus.

            </p>

            <button

              type="button"

              onClick={openAddForm}

              disabled={saveMutation.isPending}

              className="mt-5 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white"

            >

              Add First Topic

            </button>

          </div>

        ) : (

          <div className="mt-6 space-y-3">

            {topics.map((topic) => (

              <div

                key={topic.id}

                className="flex items-start gap-4 rounded-xl border border-slate-200 p-4 transition hover:bg-slate-50"

              >

                {/* Topic Order */}

                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50 font-bold text-blue-600">

                  {String(topic.order).padStart(2, '0')}

                </div>


                {/* Topic Information */}

                <div className="min-w-0 flex-1">

                  <h3 className="break-words font-semibold text-slate-900">

                    {topic.topic_name}

                  </h3>

                  <p className="mt-2 whitespace-pre-wrap break-words text-sm leading-6 text-slate-500">

                    {topic.description || 'No description available.'}

                  </p>

                </div>


                {/* Edit Topic */}

                <button

                  type="button"

                  onClick={() => openEditForm(topic)}

                  disabled={saveMutation.isPending}

                  className="flex shrink-0 items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 disabled:opacity-50"

                >

                  <Pencil size={15} />

                  Edit

                </button>

              </div>

            ))}

          </div>

        )}

      </div>


      {/* Information */}

      <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm leading-6 text-blue-700">

        Syllabus topics are connected to student progress,
        learning materials, practical tasks and presentations.

        Existing topics are preserved to protect academic records.

      </div>

    </div>

  )

}