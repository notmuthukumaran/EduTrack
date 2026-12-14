import { Construction } from 'lucide-react'


export default function ComingSoon({ title }) {

  return (

    <div>

      <h1 className="text-2xl font-bold text-slate-900">

        {title}

      </h1>

      <div className="mt-6 flex min-h-72 flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white p-8">

        <Construction
          size={45}
          className="text-blue-600"
        />

        <h2 className="mt-5 text-xl font-semibold">

          Module Integration Pending

        </h2>

        <p className="mt-2 text-center text-sm text-slate-500">

          This module will be connected to the Django REST API
          in the upcoming steps.

        </p>

      </div>

    </div>

  )

}