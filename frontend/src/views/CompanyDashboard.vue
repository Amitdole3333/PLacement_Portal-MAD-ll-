<template>
 <div class="dashboard-page">
 <!-- Page Header -->
 <div class="page-header border-bottom bg-white">
 <div class="container">
 <div class="d-flex align-items-center justify-content-between py-4 flex-wrap gap-3">
 <div>
 <h1 class="page-title mb-0">Company Dashboard</h1>
 <p class="text-muted small mb-0 mt-1" v-if="stats.company_name">
 <strong class="text-dark">{{ stats.company_name }}</strong>
 </p>
 </div>
 <div class="d-flex gap-2">
 <router-link to="/company/profile" class="btn btn-outline-dark btn-sm px-3">
 <i class="bi bi-person-gear me-1"></i> Company Profile
 </router-link>
 <router-link to="/company/drives" class="btn btn-success btn-sm px-3">
 <i class="bi bi-plus-lg me-1"></i> Manage Drives
 </router-link>
 </div>
 </div>
 </div>
 </div>

 <div class="container py-5">
 <!-- Approval Warning Banner -->
 <div v-if="approvalWarning" class="alert border mb-4 d-flex align-items-start gap-3"
 :class="stats.approval_status === 'pending' ? 'alert-warning' : 'alert-danger'">
 <i class="bi" :class="stats.approval_status === 'pending' ? 'bi-hourglass-split' : 'bi-slash-circle-fill'" style="font-size: 1.3rem; margin-top: 2px;"></i>
 <div>
 <strong>Account Status: {{ stats.approval_status }}</strong>
 <p class="mb-0 small mt-1">
 <span v-if="stats.approval_status === 'pending'">Your account is pending admin review. You will be able to post placement drives once approved.</span>
 <span v-else>Your account has been rejected or blacklisted. Please contact the placement cell for assistance.</span>
 </p>
 </div>
 </div>

 <div v-if="loading" class="text-center py-5">
 <div class="spinner-border text-success" role="status"></div>
 <p class="text-muted small mt-3">Loading dashboard...</p>
 </div>

 <div v-else>
 <div v-if="errorMsg" class="alert alert-warning border small mb-4">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ errorMsg }}
 </div>

 <!-- Stats -->
 <div class="row g-4 mb-5">
 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-success text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-briefcase-fill"></i></div>
 </div>
 <div class="stat-value">{{ stats.total_drives ?? '—' }}</div>
 <div class="stat-label">Placement Drives</div>
 <router-link to="/company/drives" class="btn btn-success btn-sm mt-3 px-3">View Drives</router-link>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-primary text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-file-earmark-text-fill"></i></div>
 </div>
 <div class="stat-value">{{ stats.total_applications ?? '—' }}</div>
 <div class="stat-label">Total Applications</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-warning text-dark p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-hourglass-split"></i></div>
 </div>
 <div class="stat-value">{{ stats.pending_applications ?? '—' }}</div>
 <div class="stat-label">Pending Review</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-info text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-list-check"></i></div>
 </div>
 <div class="stat-value">{{ stats.shortlisted ?? '—' }}</div>
 <div class="stat-label">Shortlisted</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-dark text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-trophy-fill"></i></div>
 </div>
 <div class="stat-value">{{ stats.selected ?? '—' }}</div>
 <div class="stat-label">Selected Candidates</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="card border shadow-sm h-100 bg-white">
 <div class="card-body p-4 d-flex flex-column justify-content-center align-items-center gap-3 text-center">
 <router-link to="/company/drives" class="btn btn-success w-100 fw-semibold" :disabled="stats.approval_status !== 'approved'">
 <i class="bi bi-plus-lg me-1"></i> Create New Drive
 </router-link>
 <small class="text-muted" v-if="stats.approval_status !== 'approved'">
 Available after account approval
 </small>
 </div>
 </div>
 </div>
 </div>

 <!-- Quick Actions -->
 <h6 class="fw-bold text-dark mb-3">Management</h6>
 <div class="row g-3">
 <div class="col-sm-6 col-md-3">
 <router-link to="/company/drives" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <i class="bi bi-briefcase fs-3 text-success mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">My Drives</div>
 </div>
 </router-link>
 </div>
 <div class="col-sm-6 col-md-3">
 <router-link to="/company/profile" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <i class="bi bi-building fs-3 text-primary mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">Company Profile</div>
 </div>
 </router-link>
 </div>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'CompanyDashboard',
 data() {
 return { stats: {}, loading: true, errorMsg: '' }
 },
 computed: {
 approvalWarning() {
 return this.stats.approval_status && this.stats.approval_status !== 'approved'
 }
 },
 mounted() { this.fetchStats() },
 methods: {
 async fetchStats() {
 try {
 const response = await apiClient.get('/company/dashboard')
 this.stats = response.data
 } catch (error) {
 if (error.response?.status !== 401 && error.response?.status !== 422) {
 this.errorMsg = 'Could not load dashboard data. Please refresh the page.'
 }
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
