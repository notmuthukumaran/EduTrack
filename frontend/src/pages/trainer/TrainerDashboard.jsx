import {
  BookOpen,
  Users,
  ClipboardList,
  ClipboardCheck,
  Presentation,
  CalendarDays,
} from 'lucide-react'

import StatCard from '../../components/dashboard/StatCard'
import ChartCard from '../../components/dashboard/ChartCard'
import ProgressBar from '../../components/dashboard/ProgressBar'


export default function TrainerDashboard({ data }) {

  const cards = [

    {
      title: 'Assigned Courses',
      value: data.assigned_courses,
      icon: BookOpen,
      color: 'blue',
    },

    {
      title: 'Assigned Students',
      value: data.assigned_students,
      icon: Users,
      color: 'purple',
    },

    {
      title: 'Pending Task Reviews',
      value: data.pending_task_reviews,
      icon: ClipboardList,
      color: 'orange',
    },

    {
      title: 'Completed Tasks',
      value: data.completed_tasks,
      icon: ClipboardCheck,
      color: 'green',
    },

    {
      title: 'Upcoming Presentations',
      value: data.upcoming_presentations,
      icon: CalendarDays,
      color: 'cyan',
    },

    {
      title: 'Completed Presentations',
      value: data.completed_presentations,
      icon: Presentation,
      color: 'green',
    },

  ]


  return (

    <div className="space-y-6">

      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">

        {cards.map((card) => (

          <StatCard
            key={card.title}
            {...card}
          />

        ))}

      </div>


      <ChartCard
        title="Learning Performance"
        description="Progress of your assigned students"
      >

        <div className="space-y-8">

          <ProgressBar
            title="Practical Task Completion"
            completed={data.completed_tasks}
            total={data.total_tasks}
          />

          <ProgressBar
            title="Presentation Completion"
            completed={data.completed_presentations}
            total={data.total_presentations}
          />

        </div>

      </ChartCard>


      <ChartCard
        title="Trainer Responsibilities"
        description="Manage your daily learning activities"
      >

        <div className="grid gap-4 sm:grid-cols-2">

          <div className="rounded-xl bg-orange-50 p-5">

            <h3 className="font-semibold text-orange-800">

              Task Reviews

            </h3>

            <p className="mt-2 text-sm text-orange-700">

              {data.pending_task_reviews} submissions
              awaiting review.

            </p>

          </div>


          <div className="rounded-xl bg-blue-50 p-5">

            <h3 className="font-semibold text-blue-800">

              Presentations

            </h3>

            <p className="mt-2 text-sm text-blue-700">

              {data.upcoming_presentations} upcoming
              student presentations.

            </p>

          </div>

        </div>

      </ChartCard>

    </div>

  )

}