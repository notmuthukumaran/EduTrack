import { useId } from 'react'

export default function FormField({
  label,
  name,
  type = 'text',
  value,
  onChange,
  placeholder = '',
  required = false,
  disabled = false,
  error,
  options = [],
  ...props
}) {

  const id = useId()

  const inputClass = `
    min-h-11 w-full min-w-0 rounded-xl border bg-white px-3 py-2.5
    text-base text-slate-700 outline-none sm:px-4 sm:text-sm
    transition focus:ring-2 disabled:bg-slate-100
    ${error
      ? 'border-red-400 focus:ring-red-100'
      : 'border-slate-300 focus:border-primary focus:ring-blue-100'}
  `

  const commonProps = {
    ...props,
    id,
    name,
    ...(type === 'file' ? {} : { value: value ?? '' }),
    onChange,
    required,
    disabled,
    className: inputClass,
    'aria-invalid': Boolean(error),
    'aria-describedby': error ? `${id}-error` : undefined,
  }

  return (
    <div className="min-w-0">

      <label
        htmlFor={id}
        className="mb-2 block break-words text-sm font-semibold text-slate-700"
      >
        {label}

        {required && (
          <span className="ml-1 text-red-500">*</span>
        )}
      </label>

      {type === 'textarea' ? (
        <textarea
          {...commonProps}
          placeholder={placeholder}
          rows={4}
        />
      ) : type === 'select' ? (
        <select {...commonProps}>
          <option value="">Select {label}</option>

          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      ) : (
        <input
          {...commonProps}
          type={type}
          placeholder={placeholder}
        />
      )}

      {error && (
        <p id={`${id}-error`} className="mt-1 break-words text-xs text-red-600">
          {Array.isArray(error) ? error.join(' ') : error}
        </p>
      )}

    </div>
  )
}
