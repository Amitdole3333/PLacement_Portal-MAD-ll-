<template>
 <div class="d-flex align-items-center justify-content-center vh-100 bg-white">
 <div style="width: 100%; max-width: 420px; padding: 1rem;">
 <div class="text-center mb-4">
 <i class="bi bi-building fs-1 text-primary mb-2"></i>
 <h4 class="fw-bold">University Placement Portal</h4>
 </div>

 <div class="card border shadow-sm">
 <div class="card-body p-4 p-md-5">
 <div class="mb-4 text-center">
 <h5 class="fw-bold text-dark mb-1">Student Sign In</h5>
 <p class="text-muted small">Access your placement dashboard</p>
 </div>

 <div v-if="error" class="alert alert-danger py-2 small border">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
 </div>

 <form @submit.prevent="login">
 <div class="mb-3">
 <label for="email" class="form-label fw-medium small">Email Address</label>
 <input type="email" class="form-control" id="email" v-model="form.email"
 placeholder="you@university.edu" required autocomplete="email" />
 </div>
 <div class="mb-4">
 <label for="password" class="form-label fw-medium small">Password</label>
 <input type="password" class="form-control" id="password" v-model="form.password"
 placeholder="Enter your password" required autocomplete="current-password" />
 </div>
 <button type="submit" class="btn btn-primary w-100 py-2 fw-semibold" :disabled="loading">
 <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
 {{ loading ? 'Signing in...' : 'Sign In' }}
 </button>
 </form>

 <hr class="my-4 text-muted">
 <p class="text-center text-muted small mb-0">
 Don't have an account?
 <router-link to="/student/register" class="text-primary fw-medium text-decoration-none ms-1">Register here</router-link>
 </p>
 </div>
 </div>

 <p class="text-center mt-4">
 <router-link to="/company/login" class="text-secondary small text-decoration-none me-3">Company Login</router-link>
 <router-link to="/admin/login" class="text-secondary small text-decoration-none">Admin Login</router-link>
 </p>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'StudentLogin',
 data() {
 return { form: { email: '', password: '' }, error: '', loading: false }
 },
 methods: {
 async login() {
 this.error = ''
 this.loading = true
 try {
 const response = await apiClient.post('/auth/login', this.form)
 const { access_token, user } = response.data
 if (user.role !== 'student') {
 this.error = 'This login is for students only. Please use the correct portal.'
 return
 }
 localStorage.setItem('token', access_token)
 localStorage.setItem('userRole', user.role)
 localStorage.setItem('userName', user.name)
 this.$router.push('/student/dashboard')
 } catch (err) {
 const status = err.response?.status
 if (status === 401) this.error = 'Invalid email or password. Please try again.'
 else if (status === 403) this.error = err.response?.data?.error || 'Your account is inactive. Please contact the placement cell.'
 else this.error = err.response?.data?.error || 'Login failed. Please try again.'
 } finally {
 this.loading = false
 }
 }
 }
}
</script>
