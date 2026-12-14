import {
  Users,
  UserCheck,
  GraduationCap,
  BookOpen,
  CalendarCheck,
  Wallet,
  IndianRupee,
  CalendarDays,
  ClipboardList,
  Presentation,
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
} from 'recharts'

import { Link } from 'react-router-dom'

import StatCard from '../../components/dashboard/StatCard'
import ChartCard from '../../components/dashboard/ChartCard'

import { formatCurrency } from '../../utils/formatters'


export default function AdminDashboard({ data }) {

  const attendanceData = [

    { name: 'Present', value: data.present_today },

    { name: 'Absent', value: data.absent_today },

    { name: 'Leave', value: data.leave_today },

  ]

  const attendanceColors = [
    '#10b981',
    '#ef4444',
    '#f59e0b',
  ]

  const financialData = [

    {
      name: 'Collected',
      amount: Number(data.total_collected),
    },

    {
      name: 'Outstanding',
      amount: Number(data.outstanding_fees),
    },

  ]


  const cards = [

    {
      title: 'Total Students',
      value: data.total_students,
      icon: Users,
      color: 'blue',
    },

    {
      title: 'Active Students',
      value: data.active_students,
      icon: UserCheck,
      color: 'green',
    },

    {
      title: 'Active Trainers',
      value: data.active_trainers,
      icon: GraduationCap,
      color: 'purple',
    },

    {
      title: 'Active Courses',
      value: data.active_courses,
      icon: BookOpen,
      color: 'orange',
    },

    {
      title: 'Present Today',
      value: data.present_today,
      icon: CalendarCheck,
      color: 'green',
    },

    {
      title: 'Total Revenue',
      value: formatCurrency(data.total_collected),
      icon: IndianRupee,
      color: 'blue',
    },

    {
      title: 'Outstanding Fees',
      value: formatCurrency(data.outstanding_fees),
      icon: Wallet,
      color: 'red',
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

      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">

        {cards.map((card) => (

          <StatCard
            key={card.title}
            {...card}
          />

        ))}

      </div>


      <div className="grid gap-6 xl:grid-cols-2">

        <ChartCard
          title="Today's Attendance"
          description="Recorded student attendance"
        >

          {attendanceData.every(item => item.value === 0) ? (

            <div className="flex h-72 items-center justify-center text-sm text-slate-500">

              No attendance records today.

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
                  paddingAngle={3}
                >

                  {attendanceData.map((item, index) => (

                    <Cell
                      key={item.name}
                      fill={attendanceColors[index]}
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
          title="Financial Overview"
          description="Lifetime fee collections and outstanding balances"
        >

          <ResponsiveContainer width="100%" height={280}>

            <BarChart data={financialData}>

              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis dataKey="name" />

              <YAxis
                tickFormatter={(value) =>
                  `₹${Number(value).toLocaleString('en-IN')}`
                }
                width={90}
              />

              <Tooltip
                formatter={(value) => formatCurrency(value)}
              />

              <Bar
                dataKey="amount"
                radius={[8, 8, 0, 0]}
              >

                <Cell fill="#2563eb" />

                <Cell fill="#f59e0b" />

              </Bar>

            </BarChart>

          </ResponsiveContainer>

        </ChartCard>

      </div>


      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">

        <StatCard
          title="This Month's Collection"
          value={formatCurrency(data.monthly_collection)}
          icon={IndianRupee}
          color="green"
        />

        <StatCard
          title="Pending Task Reviews"
          value={data.pending_task_reviews}
          icon={ClipboardList}
          color="purple"
        />

        <StatCard
          title="Upcoming Presentations"
          value={data.upcoming_presentations}
          icon={Presentation}
          color="cyan"
        />

      </div>


      <ChartCard
        title="Quick Navigation"
        description="Manage institute operations"
      >

        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">

          {[
            { title: 'Manage Students', path: 'students' },
            { title: 'View Attendance', path: 'attendance' },
            { title: 'Manage Fees', path: 'fees' },
            { title: 'View Reports', path: 'reports' },
          ].map((item) => (

            <Link
              key={item.path}
              to={`/admin/${item.path}`}
              className="rounded-xl border border-slate-200 p-4 text-center text-sm font-semibold text-slate-700 transition hover:border-blue-500 hover:bg-blue-50 hover:text-blue-600"
            >

              {item.title}

            </Link>

          ))}

        </div>

      </ChartCard>

    </div>

  )

}