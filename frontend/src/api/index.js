import axios from 'axios'
import router from '../router'

const apiClient = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: { 'Content-Type': 'application/json' }
})

// Automatically attach JWT token to every request
apiClient.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Globally handle 401 and 422 (Flask-JWT returns 422 for invalid/expired tokens)
// IMPORTANT: Skip login endpoints — a 401 on /auth/login means wrong password, not an expired session.
apiClient.interceptors.response.use(
  response => response,
  error => {
    const status = error.response?.status
    const url = error.config?.url || ''
    const isLoginRequest = url.includes('/auth/login') || url.includes('/auth/register')

    if ((status === 401 || status === 422) && !isLoginRequest) {
      const role = localStorage.getItem('userRole')
      localStorage.removeItem('token')
      localStorage.removeItem('userRole')
      localStorage.removeItem('userName')
      if (role === 'company') router.push('/company/login')
      else if (role === 'student') router.push('/student/login')
      else router.push('/admin/login')
    }
    return Promise.reject(error)
  }
)

export default apiClient
