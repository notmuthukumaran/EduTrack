const colors = {
  blue: 'bg-blue-50 text-blue-600',
  green: 'bg-emerald-50 text-emerald-600',
  purple: 'bg-violet-50 text-violet-600',
  orange: 'bg-orange-50 text-orange-600',
  red: 'bg-red-50 text-red-600',
  cyan: 'bg-cyan-50 text-cyan-600',
}

export default function StatCard({
  title,
  value,
  icon: Icon,
  color = 'blue',
  description,
}) {

  return (
    <div className="min-w-0 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:shadow-md sm:p-5">

      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <p className="break-words text-sm font-medium text-slate-500">
            {title}
          </p>

          <h2 className="mt-2 text-xl font-bold tabular-nums text-slate-900 [overflow-wrap:anywhere] sm:mt-3 sm:text-2xl">
            {value}
          </h2>
        </div>

        {Icon && (
          <div className={`shrink-0 rounded-xl p-2 sm:p-3 ${colors[color] || colors.blue}`}>
            <Icon size={23} />
          </div>
        )}
      </div>

      {description && (
        <p className="mt-4 break-words text-xs text-slate-500">
          {description}
        </p>
      )}

    </div>
  )
}
