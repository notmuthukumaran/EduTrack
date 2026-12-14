import {
  BookOpen,
  CalendarCheck,
  Wallet,
  ClipboardList,
  Presentation,
  CalendarDays,
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'

import StatCard from '../../components/dashboard/StatCard'
import ChartCard from '../../components/dashboard/ChartCard'
import ProgressBar from '../../components/dashboard/ProgressBar'

import { formatCurrency } from '../../utils/formatters'


export default function StudentDashboard({ data }) {

  const attendanceData = [

    { name: 'Present', value: data.present_days },

    { name: 'Absent', value: data.absent_days },

    { name: 'Leave', value: data.leave_days },

  ]

  const colors = [
    '#10b981',
    '#ef4444',
    '#f59e0b',
  ]


  const cards = [

    {
      title: 'Enrolled Courses',
      value: data.enrolled_courses,
      icon: BookOpen,
      color: 'blue',
    },

    {
      title: 'Attendance',
      value: data.total_attendance > 0
        ? `${data.attendance_percentage}%`
        : 'N/A',
      icon: CalendarCheck,
      color: 'green',
    },

    {
      title: 'Pending Fees',
      value: formatCurrency(data.pending_fees),
      icon: Wallet,
      color: 'orange',
    },

    {
      title: 'Pending Tasks',
      value: data.pending_tasks,
      icon: ClipboardList,
      color: 'purple',
    },

    {
      title: 'Upcoming Presentations',
      value: data.upcoming_presentations,
      icon: Presentation,
      color: 'cyan',
    },

    {
      title: 'Pending Leaves',
      value: data.pending_leaves,
      icon: CalendarDays,
      color: 'orange',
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


      <div className="grid gap-6 xl:grid-cols-2">

        <ChartCard
          title="My Attendance"
          description="Overall recorded attendance history"
        >

          {data.total_attendance === 0 ? (

            <div className="flex h-72 items-center justify-center text-sm text-slate-500">

              No attendance records available.

            </div>

          ) : (

            <ResponsiveContainer width="100%" height={280}>

              <PieChart>

                <Pie
                  data={attendanceData}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={65}
                  outerRadius={95}
                >

                  {attendanceData.map((item, index) => (

                    <Cell
                      key={item.name}
                      fill={colors[index]}
                    />

                  ))}

                </Pie>

                <Tooltip />

                <Legend />

              </PieChart>

            </ResponsiveContainer>

          )}

        </ChartCard>


        <ChartCard
          title="My Learning Progress"
          description="Track your course activities"
        >

          <div className="space-y-7">

            <ProgressBar
              title="Course Topics"
              completed={data.completed_topics}
              total={data.total_topics}
            />

            <ProgressBar
              title="Practical Tasks"
              completed={data.completed_tasks}
              total={data.total_tasks}
            />

            <ProgressBar
              title="Presentations"
              completed={data.completed_presentations}
              total={data.total_presentations}
            />

          </div>

        </ChartCard>

      </div>


      <ChartCard
        title="My Fee Summary"
        description="Your overall course fee details"
      >

        <div className="grid gap-4 sm:grid-cols-3">

          <div className="rounded-xl bg-slate-50 p-5">

            <p className="text-sm text-slate-500">

              Total Payable

            </p>

            <h3 className="mt-2 text-xl font-bold">

              {formatCurrency(data.total_fee)}

            </h3>

          </div>


          <div className="rounded-xl bg-emerald-50 p-5">

            <p className="text-sm text-emerald-700">

              Paid Amount

            </p>

            <h3 className="mt-2 text-xl font-bold text-emerald-700">

              {formatCurrency(data.paid_amount)}

            </h3>

          </div>


          <div className="rounded-xl bg-orange-50 p-5">

            <p className="text-sm text-orange-700">

              Outstanding Balance

            </p>

            <h3 className="mt-2 text-xl font-bold text-orange-700">

              {formatCurrency(data.pending_fees)}

            </h3>

          </div>

        </div>

      </ChartCard>

    </div>

  )

}