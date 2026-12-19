import { useRef, useState } from 'react'

import {
  Eye,
  EyeOff,
  KeyRound,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import { getApiError } from '../../utils/apiError'


export default function PasswordForm({
  isReset = false,
  onSubmit,
  onSuccess,
}) {

  const currentField = isReset
    ? 'admin_password'
    : 'current_password'

  const initialValues = {
    [currentField]: '',
    new_password: '',
    confirm_password: '',
  }

  const [form, setForm] = useState(initialValues)
  const [errors, setErrors] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [pending, setPending] = useState(false)

  const submitting = useRef(false)


  function handleChange(event) {

    const { name, value } = event.target

    setForm(previous => ({
      ...previous,
      [name]: value,
    }))

    setErrors(previous => ({
      ...previous,
      [name]: undefined,
      general: undefined,
    }))

  }


  async function handleSubmit(event) {

    event.preventDefault()

    if (submitting.current) return

    setErrors({})

    if (form.new_password !== form.confirm_password) {

      setErrors({
        confirm_password: 'Passwords do not match.',
      })

      return

    }

    if (
      !isReset &&
      form.current_password === form.new_password
    ) {

      setErrors({
        new_password: 'Choose a different password.',
      })

      return

    }

    if (
      isReset &&
      !window.confirm(
        'Reset this password and invalidate existing sessions?'
      )
    ) {

      return

    }

    submitting.current = true
    setPending(true)

    try {

      const response = await onSubmit(form)

      setForm(initialValues)
      setShowPassword(false)

      toast.success(response.message)

      await onSuccess?.()

    } catch (error) {

      const data = error.response?.data

      if (
        error.response?.status === 400 &&
        data &&
        typeof data === 'object'
      ) {

        setErrors({
          ...data,
          general:
            data.message ||
            'Please check the password fields.',
        })

      } else {

        setErrors({
          general: getApiError(error),
        })

      }

    } finally {

      submitting.current = false
      setPending(false)

    }

  }


  const fields = [

    {
      name: currentField,
      label: isReset
        ? 'Your Admin Password'
        : 'Current Password',
      autoComplete: 'current-password',
    },

    {
      name: 'new_password',
      label: isReset
        ? 'Temporary Password'
        : 'New Password',
      autoComplete: 'new-password',
    },

    {
      name: 'confirm_password',
      label: 'Confirm Password',
      autoComplete: 'new-password',
    },

  ]


  return (

    <form
      onSubmit={handleSubmit}
      className="space-y-5"
    >

      {errors.general && (

        <div
          role="alert"
          className="rounded-xl bg-red-50 p-3 text-sm text-red-700"
        >
          {errors.general}
        </div>

      )}


      {fields.map(field => (

        <div key={field.name}>

          <label
            htmlFor={`password-${field.name}`}
            className="mb-2 block text-sm font-semibold text-slate-700"
          >
            {field.label}
          </label>

          <input
            id={`password-${field.name}`}
            name={field.name}
            type={showPassword ? 'text' : 'password'}
            value={form[field.name]}
            onChange={handleChange}
            autoComplete={field.autoComplete}
            maxLength={128}
            disabled={pending}
            required
            className="min-h-11 w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-blue-500"
          />

          {errors[field.name] && (

            <p className="mt-2 text-sm text-red-600">

              {Array.isArray(errors[field.name])
                ? errors[field.name].join(' ')
                : errors[field.name]}

            </p>

          )}

        </div>

      ))}


      <button
        type="button"
        onClick={() => setShowPassword(previous => !previous)}
        className="flex items-center gap-2 text-sm text-blue-600"
      >

        {showPassword
          ? <EyeOff size={17} />
          : <Eye size={17} />}

        {showPassword
          ? 'Hide Passwords'
          : 'Show Passwords'}

      </button>


      <div className="rounded-xl bg-slate-50 p-4 text-sm text-slate-600">

        Use a strong, unique password that is not similar
        to your personal information.

        {isReset && (

          <p className="mt-2">

            The account holder must change the temporary
            password after logging in.

          </p>

        )}

      </div>


      <button
        type="submit"
        disabled={pending}
        className="flex min-h-12 w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
      >

        {pending
          ? <LoaderCircle size={18} className="animate-spin" />
          : <KeyRound size={18} />}

        {pending
          ? 'Processing...'
          : isReset
            ? 'Reset Password'
            : 'Change Password'}

      </button>

    </form>

  )

}