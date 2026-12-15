import { LoaderCircle } from 'lucide-react'

export default function LoadingState({
  message = 'Loading records...',
}) {

  return (
    <div
      role="status"
      className="flex min-h-64 flex-col items-center justify-center rounded-xl bg-white p-8"
    >

      <LoaderCircle
        size={32}
        className="animate-spin text-blue-600"
      />

      <p className="mt-4 text-sm text-slate-500">
        {message}
      </p>

    </div>
  )
}