import { useEffect, useRef, useState } from 'react'
import { Camera, X } from 'lucide-react'
import { normalizeAttendanceQr } from '../../utils/attendanceQr'

function cameraError(error) {
  if (error?.name === 'NotAllowedError' || error?.name === 'SecurityError') {
    return 'Camera permission denied. Allow camera access in your browser settings and try again.'
  }
  if (error?.name === 'NotFoundError') return 'No camera was found on this device.'
  if (error?.name === 'NotReadableError') return 'Camera is unavailable. Close other apps using the camera and try again.'
  return 'Unable to open or read the camera. Close the scanner and try again.'
}

// Mounted only after the student explicitly chooses to scan.
export default function AttendanceQrScanner({ onScan, onClose }) {
  const videoRef = useRef(null)
  const callbackRef = useRef(onScan)
  const [status, setStatus] = useState('Opening camera…')
  const [error, setError] = useState('')

  useEffect(() => {
    callbackRef.current = onScan
  }, [onScan])

  useEffect(() => {
    const video = videoRef.current
    let stopped = false
    let stream
    let frameTimer
    let expiryTimer

    function stop() {
      stopped = true
      clearTimeout(frameTimer)
      clearTimeout(expiryTimer)
      stream?.getTracks().forEach(track => track.stop())
      video.pause()
      video.srcObject = null
    }

    function fail(message) {
      if (stopped) return
      stop()
      setStatus('')
      setError(message)
    }

    function handleVisibility() {
      if (document.hidden) fail('Camera stopped because the page was hidden. Close and reopen the scanner.')
    }

    async function start() {
      if (!window.isSecureContext) {
        fail('Camera access requires HTTPS or localhost. Open the deployed secure site.')
        return
      }
      if (!navigator.mediaDevices?.getUserMedia) {
        fail('Camera access is not supported by this browser. Use a supported mobile browser or enter the token manually.')
        return
      }
      try {
        // Decode on-device; jsQR is requested only when the scanner opens.
        const { default: decode } = await import('jsqr')
        if (stopped) return

        const camera = await navigator.mediaDevices.getUserMedia({
          audio: false,
          video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } },
        })

        // A permission prompt may resolve after close, navigation or StrictMode cleanup.
        if (stopped) {
          camera.getTracks().forEach(track => track.stop())
          return
        }
        stream = camera
        video.srcObject = stream
        await video.play()
        if (stopped) return

        const canvas = document.createElement('canvas')
        const ctx = canvas.getContext('2d', { willReadFrequently: true })
        if (!ctx) throw new Error('Canvas unavailable')
        setStatus('Point the camera at the current attendance QR code.')

        function scan() {
          if (stopped) return
          try {
            if (video.readyState >= 2 && video.videoWidth && video.videoHeight) {
              const scale = Math.min(1, 960 / Math.max(video.videoWidth, video.videoHeight))
              canvas.width = Math.max(1, Math.round(video.videoWidth * scale))
              canvas.height = Math.max(1, Math.round(video.videoHeight * scale))
              ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
              const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height)
              const code = decode(pixels.data, pixels.width, pixels.height, { inversionAttempts: 'attemptBoth' })
              if (code) {
                const token = normalizeAttendanceQr(code.data)
                if (token) {
                  stop()
                  callbackRef.current(token)
                  return
                }
                setStatus('That is not an attendance QR code. Scan the code displayed by your administrator.')
              }
            }
            frameTimer = setTimeout(scan, 150)
          } catch {
            fail('Unable to read the camera. Close and reopen the scanner.')
          }
        }

        scan()
      } catch (cause) {
        if (!stopped) fail(cameraError(cause))
      }
    }

    document.addEventListener('visibilitychange', handleVisibility)
    expiryTimer = setTimeout(() => fail('Scanner timed out. Close and reopen it to scan a new code.'), 60000)
    // Deferring to a timer avoids requesting camera twice during StrictMode's
    // immediate mount/unmount probe.
    const startTimer = setTimeout(start, 0)
    return () => {
      clearTimeout(startTimer)
      document.removeEventListener('visibilitychange', handleVisibility)
      stop()
    }
  }, [])

  return (
    <section className="mt-4 space-y-3 rounded-xl border border-slate-200 bg-slate-50 p-3 sm:p-4" aria-label="Attendance QR scanner">
      <div className="flex items-center justify-between gap-3">
        <span className="flex items-center gap-2 font-semibold text-slate-800">
          <Camera size={20} /> Scan attendance QR
        </span>
        <button type="button" onClick={onClose} className="flex min-h-11 items-center gap-1 rounded-lg border bg-white px-3 text-sm font-medium text-slate-700" aria-label="Close QR scanner">
          <X size={18} /> Close
        </button>
      </div>
      <video ref={videoRef} autoPlay muted playsInline className={`aspect-video w-full rounded-lg bg-slate-900 object-contain ${error ? 'hidden' : ''}`} aria-label="Live camera preview" />
      {error ? (
        <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>
      ) : (
        <p role="status" className="text-sm text-slate-600">{status}</p>
      )}
      <p className="text-xs text-slate-500">Camera frames are processed on your device and are not uploaded.</p>
    </section>
  )
}
