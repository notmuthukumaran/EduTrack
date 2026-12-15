export default function PageHeader({
  title,
  description,
  children,
}) {

  return (
    <div className="mb-6 flex flex-wrap items-center justify-between gap-4">

      <div>
        <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">
          {title}
        </h1>

        {description && (
          <p className="mt-2 text-sm text-slate-500">
            {description}
          </p>
        )}
      </div>

      {children && (
        <div className="flex flex-wrap items-center gap-3">
          {children}
        </div>
      )}

    </div>
  )
}