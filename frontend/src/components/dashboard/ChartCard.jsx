export default function ChartCard({
  title,
  description,
  children,
}) {

  return (
    <section className="w-full min-w-0 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">

      <h2 className="break-words text-lg font-bold text-slate-900">
        {title}
      </h2>

      {description && (
        <p className="mt-1 break-words text-sm text-slate-500">
          {description}
        </p>
      )}

      <div className="mt-4 min-w-0 sm:mt-6">
        {children}
      </div>

    </section>
  )
}
