<template>
 <div class="auth-page">
 <div class="auth-wrapper-wide">
 <div class="auth-brand">
 <i class="bi bi-box-fill text-primary me-2"></i>
 <span class="fw-bold">Placement Portal</span>
 </div>

 <div class="auth-card card border shadow-sm">
 <div class="card-body p-4 p-md-5">
 <div class="mb-4">
 <div class="auth-icon-wrap bg-primary text-white mb-3">
 <i class="bi bi-person-plus-fill fs-4"></i>
 </div>
 <h4 class="fw-bold text-dark mb-1">Student Registration</h4>
 <p class="text-muted small">Create your account to access placement drives</p>
 </div>

 <div v-if="error" class="alert alert-danger py-2 small border">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
 </div>
 <div v-if="success" class="alert alert-success py-2 small border">
 <i class="bi bi-check-circle-fill me-2"></i>{{ success }}
 </div>

 <form @submit.prevent="register">
 <div class="row g-3">
 <div class="col-12">
 <label class="form-label fw-medium text-dark small">Full Name</label>
 <input type="text" class="form-control" v-model="form.name" placeholder="Your full name" required />
 </div>

 <div class="col-12">
 <label class="form-label fw-medium text-dark small">Email Address</label>
 <input type="email" class="form-control" v-model="form.email" placeholder="you@university.edu" required />
 </div>

 <div class="col-12">
 <label class="form-label fw-medium text-dark small">Password</label>
 <input type="password" class="form-control" v-model="form.password" placeholder="Minimum 6 characters" required />
 </div>

 <div class="col-md-6">
 <label class="form-label fw-medium text-dark small">Branch</label>
 <select class="form-select" v-model="form.branch" required>
 <option value="">— Select Branch —</option>
 <option>Computer Science</option>
 <option>Information Technology</option>
 <option>Electronics</option>
 <option>Mechanical</option>
 <option>Civil</option>
 <option>Electrical</option>
 <option>Chemical</option>
 </select>
 </div>

 <div class="col-md-6">
 <label class="form-label fw-medium text-dark small">Graduation Year</label>
 <input type="number" class="form-control" v-model.number="form.year"
 placeholder="e.g. 2026" min="2020" max="2030" required />
 </div>

 <div class="col-md-6">
 <label class="form-label fw-medium text-dark small">CGPA</label>
 <input type="number" class="form-control" v-model.number="form.cgpa"
 step="0.01" min="0" max="10" placeholder="e.g. 8.5" required />
 </div>

 <div class="col-md-6">
 <label class="form-label fw-medium text-dark small">Phone <span class="text-muted fw-normal">(optional)</span></label>
 <input type="text" class="form-control" v-model="form.phone" placeholder="10-digit number" />
 </div>

 <div class="col-12 mt-2">
 <button type="submit" class="btn btn-primary w-100 py-2 fw-semibold" :disabled="loading">
 <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
 {{ loading ? 'Registering...' : 'Create Account' }}
 </button>
 </div>
 </div>
 </form>

 <div class="divider my-4"></div>
 <p class="text-center text-muted small mb-0">
 Already have an account?
 <router-link to="/student/login" class="text-primary fw-medium text-decoration-none ms-1">Sign in</router-link>
 </p>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'StudentRegister',
 data() {
 return {
 form: { name: '', email: '', password: '', branch: '', year: '', cgpa: '', phone: '' },
 error: '', success: '', loading: false
 }
 },
 methods: {
 async register() {
 this.error = ''
 this.success = ''
 if (this.form.password.length < 6) { this.error = 'Password must be at least 6 characters.'; return }
 if (this.form.cgpa < 0 || this.form.cgpa > 10) { this.error = 'CGPA must be between 0 and 10.'; return }
 this.loading = true
 try {
 await apiClient.post('/auth/register/student', this.form)
 this.success = 'Account created successfully! Redirecting to login...'
 this.form = { name: '', email: '', password: '', branch: '', year: '', cgpa: '', phone: '' }
 setTimeout(() => this.$router.push('/student/login'), 1500)
 } catch (err) {
 const status = err.response?.status
 if (status === 409) this.error = 'An account with this email already exists.'
 else this.error = err.response?.data?.error || 'Registration failed. Please try again.'
 } finally {
 this.loading = false
 }
 }
 }
}
</script>

<style scoped>
@import url('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css');
</style>
