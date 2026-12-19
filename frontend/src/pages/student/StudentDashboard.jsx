import { ArrowRight, BookOpen, CalendarCheck, CalendarDays, ClipboardList, Presentation, Wallet } from "lucide-react";
import { Link } from "react-router-dom";
import StatCard from "../../components/dashboard/StatCard";
import ChartCard from "../../components/dashboard/ChartCard";
import ProgressBar from "../../components/dashboard/ProgressBar";
import { formatCurrency } from "../../utils/formatters";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function StudentDashboard({ data }) {
const attendanceData = [{name:"Present",value:Number(data.present_days || 0)},{name:"Absent",value:Number(data.absent_days || 0)},{name:"Leave",value:Number(data.leave_days || 0)}];
const attendance = attendanceData.every(item=>item.value===0) ? <div className="flex h-64 items-center justify-center text-center text-sm text-slate-500">No attendance records available.</div> : <ResponsiveContainer width="100%" height={280}><PieChart><Pie data={attendanceData} dataKey="value" nameKey="name" innerRadius="42%" outerRadius="70%" paddingAngle={3}>{attendanceData.map((item,i)=><Cell key={item.name} fill={['#10b981','#ef4444','#f59e0b'][i]}/>)}</Pie><Tooltip/><Legend/></PieChart></ResponsiveContainer>;
const cards = [
{title:"Enrolled Courses",value:data.enrolled_courses,icon:BookOpen,color:"blue"},
{title:"Attendance",value:data.total_attendance > 0 ? `${data.attendance_percentage}%` : 'N/A',icon:CalendarCheck,color:"green"},
{title:"Pending Fees",value:formatCurrency(data.pending_fees),icon:Wallet,color:"orange"},
{title:"Pending Tasks",value:data.pending_tasks,icon:ClipboardList,color:"purple"},
{title:"Upcoming Presentations",value:data.upcoming_presentations,icon:Presentation,color:"cyan"},
{title:"Pending Leaves",value:data.pending_leaves,icon:CalendarDays,color:"orange"}];
const links = [["My Attendance", "attendance"], ["My Courses", "courses"], ["My Fees", "fees"], ["Practical Tasks", "learning/tasks"]];
return <div className="min-w-0 space-y-6"><section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-7"><p className="text-xs font-semibold uppercase tracking-widest text-primary">Overview</p><h2 className="mt-2 text-2xl font-bold text-slate-900">Student dashboard</h2><p className="mt-1 text-sm text-slate-500">Your institute activity at a glance.</p></section><div className="grid min-w-0 gap-4 sm:grid-cols-2 xl:grid-cols-3">{cards.map(card=><div key={card.title} className="min-w-0"><StatCard {...card}/></div>)}</div><div className="grid min-w-0 gap-5 xl:grid-cols-2"><ChartCard title="My Attendance" description="Overall recorded attendance history">{attendance}</ChartCard><ChartCard title="My Learning Progress" description="Track your course activities"><div className="space-y-7"><ProgressBar title="Course Topics" completed={data.completed_topics} total={data.total_topics}/><ProgressBar title="Practical Tasks" completed={data.completed_tasks} total={data.total_tasks}/><ProgressBar title="Presentations" completed={data.completed_presentations} total={data.total_presentations}/></div></ChartCard></div><ChartCard title="My Fee Summary" description="Your overall course fee details"><div className="grid gap-4 sm:grid-cols-3">{[['Total Payable',data.total_fee,'bg-slate-50'],['Paid Amount',data.paid_amount,'bg-emerald-50'],['Outstanding Balance',data.pending_fees,'bg-orange-50']].map(([label,value,style])=><div key={label} className={`min-w-0 rounded-xl p-4 ${style}`}><p className="text-sm text-slate-600">{label}</p><h3 className="mt-2 break-words text-xl font-bold">{formatCurrency(value)}</h3></div>)}</div></ChartCard><ChartCard title="Quick Navigation" description="Access frequently used pages"><div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{links.map(([title,path])=><Link key={path} to={`/student/${path}`} className="flex items-center justify-between gap-2 rounded-xl border border-slate-200 p-4 text-sm font-semibold text-slate-700 hover:border-primary hover:text-primary">{title}<ArrowRight size={16} className="shrink-0"/></Link>)}</div></ChartCard></div>;
}
