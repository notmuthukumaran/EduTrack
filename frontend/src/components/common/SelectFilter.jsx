export default function SelectFilter({
  value,
  onChange,
  options,
  placeholder = 'All',
}) {

  return (
    <select
      aria-label={placeholder}
      value={value}
      onChange={(event) => onChange(event.target.value)}
      className="min-h-11 w-full min-w-0 max-w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-base text-slate-700 outline-none focus:border-primary focus:ring-2 focus:ring-blue-100 sm:w-auto sm:px-4 sm:text-sm"
    >
      <option value="">{placeholder}</option>

      {options.map((option) => (
        <option key={option.value} value={option.value}>
          {option.label}
        </option>
      ))}

    </select>
  )
}
