import {
  ChevronLeft,
  ChevronRight,
} from 'lucide-react'

export default function Pagination({
  page,
  count,
  pageSize = 10,
  onPageChange,
  disabled = false,
}) {

  const totalPages = Math.max(
    1,
    Math.ceil(count / pageSize)
  )

  const start = count === 0
    ? 0
    : (page - 1) * pageSize + 1

  const end = Math.min(
    page * pageSize,
    count
  )

  return (
    <div className="flex flex-wrap items-center justify-between gap-4 py-4">

      <p className="text-sm text-slate-500">
        Showing {start}–{end} of {count} records
      </p>

      <div className="flex items-center gap-3">

        <button
          type="button"
          aria-label="Previous page"
          disabled={disabled || page <= 1}
          onClick={() => onPageChange(page - 1)}
          className="rounded-lg border border-slate-200 bg-white p-2 text-slate-600 hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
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
          className="rounded-lg border border-slate-200 bg-white p-2 text-slate-600 hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <ChevronRight size={19} />
        </button>

      </div>

    </div>
  )
}