import { ChevronLeft, ChevronRight } from 'lucide-react'

export default function Pagination({
  page,
  count,
  pageSize = 10,
  onPageChange,
  disabled = false,
}) {

  const totalPages = Math.max(1, Math.ceil(count / pageSize))

  const start = count === 0 ? 0 : (page - 1) * pageSize + 1
  const end = Math.min(page * pageSize, count)

  const buttonClass = 'flex min-h-11 min-w-11 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40'

  return (
    <div className="flex flex-col items-center gap-3 py-4 sm:flex-row sm:flex-wrap sm:justify-between">

      <p className="text-center text-sm text-slate-500">
        Showing {start}–{end} of {count} records
      </p>

      <div className="flex items-center gap-3">
        <button
          type="button"
          aria-label="Previous page"
          disabled={disabled || page <= 1}
          onClick={() => onPageChange(page - 1)}
          className={buttonClass}
        >
          <ChevronLeft size={19} />
        </button>

        <span className="text-sm font-medium text-slate-600">
          Page {page} of {totalPages}
        </span>

        <button
          type="button"
          aria-label="Next page"
          disabled={disabled || page >= totalPages}
          onClick={() => onPageChange(page + 1)}
          className={buttonClass}
        >
          <ChevronRight size={19} />
        </button>
      </div>

    </div>
  )
}
