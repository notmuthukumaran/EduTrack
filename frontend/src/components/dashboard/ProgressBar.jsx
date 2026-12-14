export default function ProgressBar({
  title,
  completed,
  total,
}) {

  const percentage = total > 0

    ? Math.round((completed / total) * 100)

    : 0


  return (

    <div className="space-y-2">

      <div className="flex items-center justify-between gap-3">

        <p className="text-sm font-medium text-slate-700">

          {title}

        </p>

        <span className="text-sm text-slate-500">

          {completed}/{total}

        </span>

      </div>

      <div
        role="progressbar"
        aria-label={title}
        aria-valuenow={Math.min(100, Math.max(0, percentage))}
        aria-valuemin={0}
        aria-valuemax={100}
        className="h-2.5 overflow-hidden rounded-full bg-slate-100"
      >

        <div

          className="h-full rounded-full bg-blue-600 transition-all"

          style={{
            width: `${Math.min(100, Math.max(0, percentage))}%`
          }}

        />

      </div>

      <p className="text-right text-xs text-slate-500">

        {total > 0 ? `${percentage}% completed` : 'No activities yet'}

      </p>

    </div>

  )

}