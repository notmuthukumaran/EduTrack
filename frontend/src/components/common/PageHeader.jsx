export default function PageHeader({
  title,
  description,
  children,
}) {

  return (
    <div className="mb-5 flex min-w-0 flex-col gap-4 sm:mb-6 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between">

      <div className="min-w-0">
        <h1 className="break-words text-2xl font-bold text-slate-900 sm:text-3xl">
          {title}
        </h1>

        {description && (
          <p className="mt-2 break-words text-sm leading-relaxed text-slate-500">
            {description}
          </p>
        )}
      </div>

      {children && (
        <div className="flex min-w-0 flex-wrap items-center gap-3">
          {children}
        </div>
      )}

    </div>
  )
}
