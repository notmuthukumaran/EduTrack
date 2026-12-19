import { Search, X } from 'lucide-react'

export default function SearchBar({
  value,
  onChange,
  placeholder = 'Search...',
}) {

  return (
    <div className="relative w-full min-w-0 sm:max-w-sm">

      <Search
        size={19}
        className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
      />

      <input
        type="search"
        aria-label={placeholder}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="min-h-11 w-full rounded-xl border border-slate-200 bg-white py-2.5 pl-10 pr-12 text-base outline-none focus:border-primary focus:ring-2 focus:ring-blue-100 sm:text-sm [&::-webkit-search-cancel-button]:hidden"
      />

      {value && (
        <button
          type="button"
          aria-label="Clear search"
          onClick={() => onChange('')}
          className="absolute right-0 top-1/2 flex h-11 w-11 -translate-y-1/2 items-center justify-center text-slate-400 hover:text-slate-700"
        >
          <X size={17} />
        </button>
      )}

    </div>
  )
}
