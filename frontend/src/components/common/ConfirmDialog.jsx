import { useEffect, useRef, useId } from 'react'
import { AlertTriangle, LoaderCircle } from 'lucide-react'

export default function ConfirmDialog({
  open,
  title = 'Confirm Action',
  message,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  onConfirm,
  onCancel,
  loading = false,
  danger = true,
}) {

  const dialogRef = useRef(null)
  const titleId = useId()
  const messageId = useId()

  useEffect(() => {
    const dialog = dialogRef.current

    if (!dialog) return

    if (open && !dialog.open) {
      dialog.showModal()
    }

    if (!open && dialog.open) {
      dialog.close()
    }
  }, [open])

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      aria-describedby={messageId}
      onCancel={(event) => {
        event.preventDefault()

        if (!loading) {
          onCancel()
        }
      }}
      className="fixed inset-0 m-auto max-h-[calc(100dvh-2rem)] w-[calc(100%-2rem)] max-w-md overflow-y-auto rounded-2xl bg-white p-4 shadow-xl backdrop:bg-black/50 sm:p-6"
    >
      <div className={`mb-4 inline-flex rounded-full p-3 ${
        danger ? 'bg-red-50 text-red-600' : 'bg-blue-50 text-blue-600'
      }`}>
        <AlertTriangle size={26} />
      </div>

      <h2 id={titleId} className="break-words text-xl font-bold text-slate-900">
        {title}
      </h2>

      <p id={messageId} className="mt-3 break-words text-sm leading-relaxed text-slate-500">
        {message}
      </p>

      <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          autoFocus
          onClick={onCancel}
          disabled={loading}
          className="min-h-11 rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
        >
          {cancelText}
        </button>

        <button
          type="button"
          onClick={onConfirm}
          disabled={loading}
          className={`flex min-h-11 items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-50 ${
            danger ? 'bg-red-600 hover:bg-red-700' : 'bg-blue-600 hover:bg-blue-700'
          }`}
        >
          {loading && <LoaderCircle size={17} className="animate-spin" />}
          {loading ? 'Processing...' : confirmText}
        </button>
      </div>
    </dialog>
  )
}
