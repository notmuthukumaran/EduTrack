import {
  useEffect,
  useState,
} from 'react'

import { useQueryClient } from '@tanstack/react-query'

import { AuthContext } from './AuthContextValue'

import {
  loginUser,
  logoutUser,
  getCurrentUser,
} from '../api/auth'


export function AuthProvider({ children }) {

  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [sessionError, setSessionError] = useState(false)

  const queryClient = useQueryClient()


  useEffect(() => {

    let cancelled = false

    getCurrentUser()

      .then((currentUser) => {

        if (!cancelled) {

          setUser(currentUser)
          setSessionError(false)

        }

      })

      .catch((error) => {

        if (!cancelled) {

          setUser(null)

          setSessionError(
            ![401, 403].includes(error.response?.status)
          )

        }

      })

      .finally(() => {

        if (!cancelled) {

          setLoading(false)

        }

      })

    return () => {

      cancelled = true

    }

  }, [])


  async function restoreSession() {

    setLoading(true)
    setSessionError(false)

    try {

      const currentUser = await getCurrentUser()

      setUser(currentUser)

    } catch (error) {

      setUser(null)

      setSessionError(
        ![401, 403].includes(error.response?.status)
      )

    } finally {

      setLoading(false)

    }

  }


  async function login(credentials) {

    const data = await loginUser(credentials)

    queryClient.clear()

    setUser(data.user)
    setSessionError(false)

    return data.user

  }


  async function logout() {

    await logoutUser()

    queryClient.clear()

    setUser(null)
    setSessionError(false)

  }


  return (

    <AuthContext.Provider
      value={{
        user,
        loading,
        sessionError,
        restoreSession,
        login,
        logout,
        isAuthenticated: Boolean(user),
      }}
    >

      {children}

    </AuthContext.Provider>

  )

}