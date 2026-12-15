const statusColors = {

  active: 'bg-emerald-50 text-emerald-700',

  inactive: 'bg-slate-100 text-slate-600',

  completed: 'bg-blue-50 text-blue-700',

  discontinued: 'bg-red-50 text-red-700',

  pending: 'bg-amber-50 text-amber-700',

  approved: 'bg-emerald-50 text-emerald-700',

  rejected: 'bg-red-50 text-red-700',

  cancelled: 'bg-red-50 text-red-700',

  present: 'bg-emerald-50 text-emerald-700',

  absent: 'bg-red-50 text-red-700',

  leave: 'bg-amber-50 text-amber-700',

  paid: 'bg-emerald-50 text-emerald-700',

  unpaid: 'bg-red-50 text-red-700',

  partial: 'bg-amber-50 text-amber-700',

  scheduled: 'bg-blue-50 text-blue-700',

  rescheduled: 'bg-amber-50 text-amber-700',

  submitted: 'bg-violet-50 text-violet-700',

  assigned: 'bg-blue-50 text-blue-700',

  revision_required: 'bg-orange-50 text-orange-700',

  in_progress: 'bg-blue-50 text-blue-700',

  not_started: 'bg-slate-100 text-slate-600',

  published: 'bg-emerald-50 text-emerald-700',

  draft: 'bg-slate-100 text-slate-600',

  archived: 'bg-slate-100 text-slate-600',

}

export default function StatusBadge({ status }) {

  const value = String(status || 'unknown').toLowerCase()

  const color = statusColors[value]
    || 'bg-slate-100 text-slate-600'

  return (
    <span
      className={`inline-flex whitespace-nowrap rounded-full px-3 py-1 text-xs font-semibold capitalize ${color}`}
    >
      {value.replaceAll('_', ' ')}
    </span>
  )
}