import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import { Bell, CheckCheck, X } from 'lucide-react'
import { toast } from 'sonner'

import { useAuth } from '../../hooks/useAuth'

import {
  getNotificationPreview,
  markNotificationRead,
  markAllNotificationsRead,
} from '../../api/notifications'

export default function NotificationBell() {

  const { user } = useAuth()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const [open, setOpen] = useState(false)

  const seenIds = useRef(new Set())
  const initialized = useRef(false)
  const containerRef = useRef(null)
  const buttonRef = useRef(null)

  // Fetch notifications every ten seconds.
  const query = useQuery({
    queryKey: ['notifications', 'preview', user?.id],
    queryFn: getNotificationPreview,
    enabled: !!user?.id,
    refetchInterval: 10000,
    staleTime: 0,
  })

  useEffect(() => {
    seenIds.current = new Set()
    initialized.current = false
  }, [user?.id])

  // Display a toast only for newly received unread notifications.
  useEffect(() => {
    if (!query.data) return

    const notifications = query.data.latest_notifications || []

    if (!initialized.current) {
      notifications.forEach((item) => {
        seenIds.current.add(item.id)
      })

      initialized.current = true
      return
    }

    notifications.forEach((item) => {
      if (!seenIds.current.has(item.id)) {
        seenIds.current.add(item.id)

        if (!item.is_read) {
          toast.info(item.title, {
            description: item.message,
            duration: 5000,
          })
        }
      }
    })
  }, [query.data])

  // Close the panel on outside taps or Escape.
  useEffect(() => {
    if (!open) return

    function handleOutsideClick(event) {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setOpen(false)
      }
    }

    function handleKeyDown(event) {
      if (event.key === 'Escape') {
        setOpen(false)
        buttonRef.current?.focus()
      }
    }

    document.addEventListener('pointerdown', handleOutsideClick)
    document.addEventListener('keydown', handleKeyDown)

    return () => {
      document.removeEventListener('pointerdown', handleOutsideClick)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [open])

  const refreshNotifications = () => {
    queryClient.invalidateQueries({
      queryKey: ['notifications'],
    })
  }

  const readMutation = useMutation({
    mutationFn: markNotificationRead,
    onSuccess: refreshNotifications,
    onError: () => {
      toast.error('Unable to update notification.')
    },
  })

  const readAllMutation = useMutation({
    mutationFn: markAllNotificationsRead,
    onSuccess: refreshNotifications,
    onError: () => {
      toast.error('Unable to update notifications.')
    },
  })

  const handleNotificationClick = async (item) => {
    try {
      if (!item.is_read) {
        await readMutation.mutateAsync(item.id)
      }

      setOpen(false)

      const target = item.target_url || ''

      if (target.startsWith(`/${user.role}/`) && !target.includes('\\')) {
        navigate(target)
      } else {
        navigate(`/${user.role}/notifications`)
      }
    } catch {
      // Error is displayed by the mutation.
    }
  }

  const unreadCount = query.data?.unread_count || 0
  const notifications = query.data?.latest_notifications || []

  return (
    <div ref={containerRef} className="relative shrink-0">

      <button
        ref={buttonRef}
        type="button"
        aria-label={`Notifications, ${unreadCount} unread`}
        aria-expanded={open}
        onClick={() => setOpen((previous) => !previous)}
        className="relative flex h-11 w-11 items-center justify-center rounded-lg text-slate-600 hover:bg-slate-100"
      >
        <Bell size={23} />

        {unreadCount > 0 && (
          <span className="absolute right-0 top-0 flex min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-xs font-bold text-white">
            {unreadCount > 99 ? '99+' : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="fixed inset-x-3 top-20 z-50 flex max-h-[calc(100dvh-6rem)] flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl lg:absolute lg:inset-x-auto lg:right-0 lg:top-full lg:mt-2 lg:w-96">

          <div className="flex shrink-0 items-center justify-between gap-3 border-b p-3 sm:p-4">
            <div className="min-w-0">
              <h2 className="font-semibold">Notifications</h2>
              <p className="text-xs text-slate-500">
                {unreadCount} unread notifications
              </p>
            </div>

            <button
              type="button"
              aria-label="Close notifications"
              onClick={() => {
                setOpen(false)
                buttonRef.current?.focus()
              }}
              className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg hover:bg-slate-100"
            >
              <X size={19} />
            </button>
          </div>

          {unreadCount > 0 && (
            <button
              type="button"
              disabled={readAllMutation.isPending}
              onClick={() => readAllMutation.mutate()}
              className="flex min-h-11 w-full shrink-0 items-center gap-2 border-b px-4 py-3 text-sm text-blue-600 disabled:opacity-50"
            >
              <CheckCheck size={17} />
              Mark all as read
            </button>
          )}

          {/* Scroll only the notification list. */}
          <div className="min-h-0 max-h-96 flex-1 overflow-y-auto overscroll-contain">
            {query.isPending && (
              <p className="p-6 text-center text-sm text-slate-500">
                Loading notifications...
              </p>
            )}

            {query.isError && (
              <p className="p-6 text-center text-sm text-red-600">
                Unable to load notifications.
              </p>
            )}

            {notifications.map((item) => (
              <button
                key={item.id}
                type="button"
                disabled={readMutation.isPending}
                onClick={() => handleNotificationClick(item)}
                className={`block w-full border-b p-4 text-left hover:bg-slate-50 ${
                  !item.is_read ? 'bg-blue-50' : 'bg-white'
                }`}
              >
                <div className="flex items-center gap-2">
                  {!item.is_read && (
                    <span className="h-2 w-2 shrink-0 rounded-full bg-blue-600" />
                  )}

                  <p className="min-w-0 break-words text-sm font-semibold">
                    {item.title}
                  </p>
                </div>

                <p className="mt-1 line-clamp-2 break-words text-sm text-slate-600">
                  {item.message}
                </p>

                <p className="mt-2 text-xs text-slate-400">
                  {new Date(item.created_at).toLocaleString('en-IN')}
                </p>
              </button>
            ))}

            {!query.isPending && !query.isError && !notifications.length && (
              <p className="p-8 text-center text-sm text-slate-500">
                No notifications yet.
              </p>
            )}
          </div>

          <Link
            to={`/${user.role}/notifications`}
            onClick={() => setOpen(false)}
            className="block shrink-0 p-4 text-center text-sm font-medium text-blue-600"
          >
            View All Notifications
          </Link>

        </div>
      )}

    </div>
  )
}
