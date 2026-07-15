<template>
 <div class="auth-page">
 <div class="auth-wrapper">
 <div class="auth-brand">
 <i class="bi bi-box-fill text-primary me-2"></i>
 <span class="fw-bold">Placement Portal</span>
 </div>

 <div class="auth-card card border shadow-sm">
 <div class="card-body p-4 p-md-5">
 <div class="mb-4">
 <div class="auth-icon-wrap bg-success text-white mb-3">
 <i class="bi bi-building-add fs-4"></i>
 </div>
 <h4 class="fw-bold text-dark mb-1">Register Your Company</h4>
 <p class="text-muted small">Submit your details. Admin will review and approve your account.</p>
 </div>

 <div v-if="errorMessage" class="alert alert-danger py-2 small border">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ errorMessage }}
 </div>
 <div v-if="successMessage" class="alert alert-success py-2 small border">
 <i class="bi bi-check-circle-fill me-2"></i>{{ successMessage }}
 </div>

 <form @submit.prevent="handleRegister">
 <div class="mb-3">
 <label class="form-label fw-medium text-dark small">Company Name</label>
 <input type="text" class="form-control" v-model="form.company_name" placeholder="Your company name" required />
 </div>
 <div class="mb-3">
 <label class="form-label fw-medium text-dark small">HR Contact Name</label>
 <input type="text" class="form-control" v-model="form.hr_name" placeholder="HR manager's full name" required />
 </div>
 <div class="mb-3">
 <label class="form-label fw-medium text-dark small">Official Email</label>
 <input type="email" class="form-control" v-model="form.email" placeholder="hr@company.com" required />
 </div>
 <div class="mb-3">
 <label class="form-label fw-medium text-dark small">Password</label>
 <input type="password" class="form-control" v-model="form.password" placeholder="Minimum 6 characters" required />
 </div>
 <div class="mb-4">
 <label class="form-label fw-medium text-dark small">Website <span class="text-muted fw-normal">(optional)</span></label>
 <input type="url" class="form-control" v-model="form.website" placeholder="https://yourcompany.com" />
 </div>
 <button type="submit" class="btn btn-success w-100 py-2 fw-semibold" :disabled="loading">
 <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
 {{ loading ? 'Submitting...' : 'Submit for Approval' }}
 </button>
 </form>

 <div class="divider my-4"></div>
 <p class="text-center text-muted small mb-0">
 Already registered?
 <router-link to="/company/login" class="text-success fw-medium text-decoration-none ms-1">Sign in</router-link>
 </p>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'CompanyRegister',
 data() {
 return {
 form: { company_name: '', hr_name: '', email: '', password: '', website: '' },
 errorMessage: '', successMessage: '', loading: false
 }
 },
 methods: {
 async handleRegister() {
 this.loading = true
 this.errorMessage = ''
 this.successMessage = ''
 try {
 await apiClient.post('/auth/register/company', this.form)
 this.successMessage = 'Registration submitted! Please wait for admin approval before logging in.'
 this.form = { company_name: '', hr_name: '', email: '', password: '', website: '' }
 } catch (error) {
 const status = error.response?.status
 if (status === 409) this.errorMessage = 'A company with this email is already registered.'
 else this.errorMessage = error.response?.data?.error || 'Registration failed. Please try again.'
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
