import {
  AlertCircle,
  RefreshCw,
} from 'lucide-react'

export default function ErrorState({
  title = 'Something went wrong',
  message = 'Unable to load records.',
  onRetry,
}) {

  return (
    <div
      role="alert"
      className="flex min-h-64 flex-col items-center justify-center rounded-xl border border-red-100 bg-white p-8 text-center"
    >

      <div className="rounded-full bg-red-50 p-4">
        <AlertCircle
          size={32}
          className="text-red-600"
        />
      </div>

      <h3 className="mt-4 font-semibold text-slate-800">
        {title}
      </h3>

      <p className="mt-2 text-sm text-slate-500">
        {message}
      </p>

      {onRetry && (

        <button
          type="button"
          onClick={onRetry}
          className="mt-5 flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >

          <RefreshCw size={16} />

          Try Again

        </button>

      )}

    </div>
  )
}