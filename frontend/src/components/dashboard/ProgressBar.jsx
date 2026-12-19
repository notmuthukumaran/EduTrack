export default function ProgressBar({
  title,
  completed,
  total,
}) {

  const percentage = total > 0
    ? Math.round((completed / total) * 100)
    : 0

  const progress = Math.min(100, Math.max(0, percentage))

  return (
    <div className="min-w-0 space-y-2">

      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="min-w-0 break-words text-sm font-medium text-slate-700">
          {title}
        </p>

        <span className="shrink-0 text-sm tabular-nums text-slate-500">
          {completed}/{total}
        </span>
      </div>

      <div
        role="progressbar"
        aria-label={title}
        aria-valuenow={progress}
        aria-valuemin={0}
        aria-valuemax={100}
        className="h-2.5 overflow-hidden rounded-full bg-slate-100"
      >
        <div
          className="h-full rounded-full bg-primary transition-all motion-reduce:transition-none"
          style={{ width: `${progress}%` }}
        />
      </div>

      <p className="text-right text-xs text-slate-500">
        {total > 0 ? `${percentage}% completed` : 'No activities yet'}
      </p>

    </div>
  )
}
