import { LoaderCircle } from 'lucide-react'


export default function LoadingScreen() {

  return (

    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50">

      <LoaderCircle
        size={40}
        className="animate-spin text-blue-600"
      />

      <p className="mt-4 font-medium text-slate-500">

        Loading EduTrack...

      </p>

    </div>

  )

}