import { ArrowRight, BookOpen, CalendarCheck, CalendarDays, ClipboardList, GraduationCap, IndianRupee, Presentation, UserCheck, Users, Wallet } from "lucide-react";
import { Link } from "react-router-dom";
import StatCard from "../../components/dashboard/StatCard";
import ChartCard from "../../components/dashboard/ChartCard";
import { formatCurrency } from "../../utils/formatters";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid } from "recharts";

export default function AdminDashboard({ data }) {
const attendanceData = [{name:"Present",value:Number(data.present_today || 0)},{name:"Absent",value:Number(data.absent_today || 0)},{name:"Leave",value:Number(data.leave_today || 0)}];
const attendance = attendanceData.every(item=>item.value===0) ? <div className="flex h-64 items-center justify-center text-center text-sm text-slate-500">No attendance records available.</div> : <ResponsiveContainer width="100%" height={280}><PieChart><Pie data={attendanceData} dataKey="value" nameKey="name" innerRadius="42%" outerRadius="70%" paddingAngle={3}>{attendanceData.map((item,i)=><Cell key={item.name} fill={['#10b981','#ef4444','#f59e0b'][i]}/>)}</Pie><Tooltip/><Legend/></PieChart></ResponsiveContainer>;
const cards = [
{title:"Total Students",value:data.total_students,icon:Users,color:"blue"},
{title:"Active Students",value:data.active_students,icon:UserCheck,color:"green"},
{title:"Active Trainers",value:data.active_trainers,icon:GraduationCap,color:"purple"},
{title:"Active Courses",value:data.active_courses,icon:BookOpen,color:"orange"},
{title:"Present Today",value:data.present_today,icon:CalendarCheck,color:"green"},
{title:"Total Revenue",value:formatCurrency(data.total_collected),icon:IndianRupee,color:"blue"},
{title:"Outstanding Fees",value:formatCurrency(data.outstanding_fees),icon:Wallet,color:"red"},
{title:"Pending Leaves",value:data.pending_leaves,icon:CalendarDays,color:"orange"},
{title:"This Month\u2019s Collection",value:formatCurrency(data.monthly_collection),icon:IndianRupee,color:"green"},
{title:"Pending Task Reviews",value:data.pending_task_reviews,icon:ClipboardList,color:"purple"},
{title:"Upcoming Presentations",value:data.upcoming_presentations,icon:Presentation,color:"cyan"}];
const links = [["Manage Students", "students"], ["View Attendance", "attendance"], ["Manage Fees", "fees"], ["View Reports", "reports"]];
return <div className="min-w-0 space-y-6"><section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-7"><p className="text-xs font-semibold uppercase tracking-widest text-primary">Overview</p><h2 className="mt-2 text-2xl font-bold text-slate-900">Admin dashboard</h2><p className="mt-1 text-sm text-slate-500">Your institute activity at a glance.</p></section><div className="grid min-w-0 gap-4 sm:grid-cols-2 xl:grid-cols-4">{cards.map(card=><div key={card.title} className="min-w-0"><StatCard {...card}/></div>)}</div><div className="grid min-w-0 gap-5 xl:grid-cols-2"><ChartCard title="Today's Attendance" description="Recorded student attendance">{attendance}</ChartCard><ChartCard title="Financial Overview" description="Lifetime collections and outstanding balances"><ResponsiveContainer width="100%" height={280}><BarChart data={[{name:'Collected',amount:Number(data.total_collected)},{name:'Outstanding',amount:Number(data.outstanding_fees)}]}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="name" tick={{fontSize:12}}/><YAxis width={72} tick={{fontSize:11}} tickFormatter={v=>`₹${Number(v).toLocaleString('en-IN',{notation:'compact'})}`}/><Tooltip formatter={v=>formatCurrency(v)}/><Bar dataKey="amount" radius={[6,6,0,0]}><Cell fill="var(--color-primary)"/><Cell fill="#f59e0b"/></Bar></BarChart></ResponsiveContainer></ChartCard></div><ChartCard title="Quick Navigation" description="Access frequently used pages"><div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{links.map(([title,path])=><Link key={path} to={`/admin/${path}`} className="flex items-center justify-between gap-2 rounded-xl border border-slate-200 p-4 text-sm font-semibold text-slate-700 hover:border-primary hover:text-primary">{title}<ArrowRight size={16} className="shrink-0"/></Link>)}</div></ChartCard></div>;
}
