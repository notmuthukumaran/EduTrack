import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import { useQueryClient } from '@tanstack/react-query'

import {
  loginUser,
  logoutUser,
  getCurrentUser,
} from '../api/auth'


const AuthContext = createContext(null)


export function AuthProvider({ children }) {

  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [sessionError, setSessionError] = useState(false)

  const queryClient = useQueryClient()


  async function restoreSession() {

    setLoading(true)
    setSessionError(false)

    try {

      const currentUser = await getCurrentUser()

      setUser(currentUser)

    } catch (error) {

      setUser(null)

      if (![401, 403].includes(error.response?.status)) {

        setSessionError(true)

      }

    } finally {

      setLoading(false)

    }

  }


  useEffect(() => {

    restoreSession()

  }, [])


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


export function useAuth() {

  return useContext(AuthContext)

}