import {
  LayoutDashboard,
  Users,
  UserRound,
  GraduationCap,
  CalendarCheck,
  Wallet,
  CalendarDays,
  BookOpen,
  Presentation,
  Bell,
  Megaphone,
  ChartNoAxesCombined,
  Settings,
} from 'lucide-react'


export const navigation = {

  admin: [

    { name: 'Dashboard', path: 'dashboard', icon: LayoutDashboard },
    { name: 'Students', path: 'students', icon: Users },
    { name: 'Trainers', path: 'trainers', icon: UserRound },
    { name: 'Courses', path: 'courses', icon: GraduationCap },
    { name: 'Attendance', path: 'attendance', icon: CalendarCheck },
    { name: 'Fees', path: 'fees', icon: Wallet },
    { name: 'Leave Management', path: 'leaves', icon: CalendarDays },
    { name: 'Learning', path: 'learning', icon: BookOpen },
    { name: 'Presentations', path: 'presentations', icon: Presentation },
    { name: 'Notifications', path: 'notifications', icon: Bell },
    { name: 'Announcements', path: 'announcements', icon: Megaphone },
    { name: 'Reports', path: 'reports', icon: ChartNoAxesCombined },
    { name: 'Settings', path: 'settings', icon: Settings },

  ],

  trainer: [

    { name: 'Dashboard', path: 'dashboard', icon: LayoutDashboard },
    { name: 'My Profile', path: 'profile', icon: UserRound },
    { name: 'My Courses', path: 'courses', icon: GraduationCap },
    { name: 'Learning', path: 'learning', icon: BookOpen },
    { name: 'Presentations', path: 'presentations', icon: Presentation },
    { name: 'Notifications', path: 'notifications', icon: Bell },
    { name: 'Announcements', path: 'announcements', icon: Megaphone },

  ],

  student: [

    { name: 'Dashboard', path: 'dashboard', icon: LayoutDashboard },
    { name: 'My Profile', path: 'profile', icon: UserRound },
    { name: 'My Courses', path: 'courses', icon: GraduationCap },
    { name: 'Attendance', path: 'attendance', icon: CalendarCheck },
    { name: 'My Fees', path: 'fees', icon: Wallet },
    { name: 'Leave', path: 'leaves', icon: CalendarDays },
    { name: 'Learning', path: 'learning', icon: BookOpen },
    { name: 'Presentations', path: 'presentations', icon: Presentation },
    { name: 'Notifications', path: 'notifications', icon: Bell },
    { name: 'Announcements', path: 'announcements', icon: Megaphone },

  ],

}