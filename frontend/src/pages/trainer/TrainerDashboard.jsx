import { ArrowRight, BookOpen, CalendarDays, ClipboardCheck, ClipboardList, Presentation, Users } from "lucide-react";
import { Link } from "react-router-dom";
import StatCard from "../../components/dashboard/StatCard";
import ChartCard from "../../components/dashboard/ChartCard";
import ProgressBar from "../../components/dashboard/ProgressBar";

export default function TrainerDashboard({ data }) {

const cards = [
{title:"Assigned Courses",value:data.assigned_courses,icon:BookOpen,color:"blue"},
{title:"Assigned Students",value:data.assigned_students,icon:Users,color:"purple"},
{title:"Pending Task Reviews",value:data.pending_task_reviews,icon:ClipboardList,color:"orange"},
{title:"Completed Tasks",value:data.completed_tasks,icon:ClipboardCheck,color:"green"},
{title:"Upcoming Presentations",value:data.upcoming_presentations,icon:CalendarDays,color:"cyan"},
{title:"Completed Presentations",value:data.completed_presentations,icon:Presentation,color:"green"}];
const links = [["My Courses", "courses"], ["Practical Tasks", "learning/tasks"], ["Presentations", "presentations"], ["Learning Progress", "learning/progress"]];
return <div className="min-w-0 space-y-6"><section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-7"><p className="text-xs font-semibold uppercase tracking-widest text-primary">Overview</p><h2 className="mt-2 text-2xl font-bold text-slate-900">Trainer dashboard</h2><p className="mt-1 text-sm text-slate-500">Your institute activity at a glance.</p></section><div className="grid min-w-0 gap-4 sm:grid-cols-2 xl:grid-cols-3">{cards.map(card=><div key={card.title} className="min-w-0"><StatCard {...card}/></div>)}</div><ChartCard title="Learning Performance" description="Progress of your assigned students"><div className="space-y-8"><ProgressBar title="Practical Task Completion" completed={data.completed_tasks} total={data.total_tasks}/><ProgressBar title="Presentation Completion" completed={data.completed_presentations} total={data.total_presentations}/></div></ChartCard><ChartCard title="Trainer Responsibilities" description="Manage your daily learning activities"><div className="grid gap-4 sm:grid-cols-2"><div className="rounded-xl bg-orange-50 p-5"><h3 className="font-semibold text-orange-800">Task Reviews</h3><p className="mt-2 text-sm text-orange-700">{data.pending_task_reviews} submissions awaiting review.</p></div><div className="rounded-xl bg-blue-50 p-5"><h3 className="font-semibold text-blue-800">Presentations</h3><p className="mt-2 text-sm text-blue-700">{data.upcoming_presentations} upcoming student presentations.</p></div></div></ChartCard><ChartCard title="Quick Navigation" description="Access frequently used pages"><div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{links.map(([title,path])=><Link key={path} to={`/trainer/${path}`} className="flex items-center justify-between gap-2 rounded-xl border border-slate-200 p-4 text-sm font-semibold text-slate-700 hover:border-primary hover:text-primary">{title}<ArrowRight size={16} className="shrink-0"/></Link>)}</div></ChartCard></div>;
}
