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

    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">

      <div className="flex items-start justify-between gap-3">

        <div className="min-w-0">

          <p className="text-sm font-medium text-slate-500">

            {title}

          </p>

          <h2 className="mt-3 break-words text-2xl font-bold text-slate-900">

            {value}

          </h2>

        </div>

        <div className={`shrink-0 rounded-xl p-3 ${colors[color] || colors.blue}`}>

          <Icon size={23} />

        </div>

      </div>

      {description && (

        <p className="mt-4 text-xs text-slate-500">

          {description}

        </p>

      )}

    </div>

  )

}