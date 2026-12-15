import { Inbox } from 'lucide-react'

export default function EmptyState({
  title = 'No records found',
  description = 'There are no records to display.',
  children,
}) {

  return (
    <div className="flex min-h-64 flex-col items-center justify-center p-8 text-center">

      <div className="rounded-full bg-slate-100 p-4 text-slate-400">
        <Inbox size={32} />
      </div>

      <h3 className="mt-4 font-semibold text-slate-800">
        {title}
      </h3>

      <p className="mt-2 text-sm text-slate-500">
        {description}
      </p>

      {children && (
        <div className="mt-5">
          {children}
        </div>
      )}

    </div>
  )
}