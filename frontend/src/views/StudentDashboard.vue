<template>
 <div class="dashboard-page">
 <!-- Page Header -->
 <div class="page-header border-bottom bg-white">
 <div class="container">
 <div class="d-flex align-items-center justify-content-between py-4 flex-wrap gap-3">
 <div>
 <h1 class="page-title mb-0">My Dashboard</h1>
 <p class="text-muted small mb-0 mt-1" v-if="stats.name">
 Welcome back, <strong class="text-dark">{{ stats.name }}</strong>
 </p>
 </div>
 <router-link to="/student/drives" class="btn btn-primary btn-sm px-4 py-2">
 <i class="bi bi-search me-2"></i>Browse Placement Drives
 </router-link>
 </div>
 </div>
 </div>

 <div class="container py-5">
 <div v-if="loading" class="text-center py-5">
 <div class="spinner-border text-primary" role="status"></div>
 <p class="text-muted small mt-3">Loading your dashboard...</p>
 </div>

 <div v-else>
 <div v-if="errorMsg" class="alert alert-warning border small mb-4">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ errorMsg }}
 </div>

 <!-- Stats -->
 <div class="row g-4 mb-5">
 <div class="col-6 col-md-3">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="stat-icon bg-primary text-white mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-file-earmark-text-fill"></i></div>
 <div class="stat-value">{{ stats.total_applications ?? '—' }}</div>
 <div class="stat-label">Total Applications</div>
 <router-link to="/student/applications" class="stretched-link text-decoration-none"></router-link>
 </div>
 </div>
 </div>
 <div class="col-6 col-md-3">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="stat-icon bg-info text-white mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-list-check"></i></div>
 <div class="stat-value">{{ stats.shortlisted ?? '—' }}</div>
 <div class="stat-label">Shortlisted</div>
 </div>
 </div>
 </div>
 <div class="col-6 col-md-3">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="stat-icon bg-success text-white mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-trophy-fill"></i></div>
 <div class="stat-value">{{ stats.selected ?? '—' }}</div>
 <div class="stat-label">Selected</div>
 </div>
 </div>
 </div>
 <div class="col-6 col-md-3">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="stat-icon bg-danger text-white mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-x-circle-fill"></i></div>
 <div class="stat-value">{{ stats.rejected ?? '—' }}</div>
 <div class="stat-label">Not Selected</div>
 </div>
 </div>
 </div>
 </div>

 <!-- Profile + Actions -->
 <div class="row g-4">
 <!-- Profile Summary -->
 <div class="col-lg-5">
 <div class="card border shadow-sm h-100">
 <div class="card-body p-4">
 <h6 class="fw-bold text-dark mb-4 pb-2 border-bottom">Profile Overview</h6>
 <div class="profile-row d-flex justify-content-between mb-2">
 <span class="profile-label text-muted">Email :</span>
 <span class="profile-value fw-medium text-end">{{ stats.email }}</span>
 </div>
 <div class="profile-row d-flex justify-content-between mb-2">
 <span class="profile-label text-muted">Phone :</span>
 <span class="profile-value fw-medium text-end">{{ stats.phone || 'Not provided' }}</span>
 </div>
 <div class="profile-row d-flex justify-content-between mb-2">
 <span class="profile-label text-muted">Branch :</span>
 <span class="profile-value fw-medium text-end">{{ stats.branch }}</span>
 </div>
 <div class="profile-row d-flex justify-content-between mb-2">
 <span class="profile-label text-muted">CGPA :</span>
 <span class="profile-value fw-bold text-end">{{ stats.cgpa }}</span>
 </div>
 <div class="profile-row d-flex justify-content-between mb-2">
 <span class="profile-label text-muted">Grad. Year :</span>
 <span class="profile-value fw-medium text-end">{{ stats.year }}</span>
 </div>
 <div class="profile-row d-flex justify-content-between mb-3 align-items-center">
 <span class="profile-label text-muted">Resume :</span>
 <span v-if="stats.resume" class="badge bg-success text-white border border-success px-2 py-1 small">
 <i class="bi bi-check-circle-fill me-1"></i>Uploaded
 </span>
 <span v-else class="badge bg-warning text-dark border border-warning px-2 py-1 small">
 <i class="bi bi-exclamation-circle-fill me-1"></i>Not uploaded
 </span>
 </div>
 <router-link to="/student/profile" class="btn btn-outline-dark btn-sm mt-3 w-100">
 <i class="bi bi-pencil me-2"></i>Edit Profile & Resume
 </router-link>
 </div>
 </div>
 </div>

 <!-- Quick Actions -->
 <div class="col-lg-7">
 <div class="card border shadow-sm h-100">
 <div class="card-body p-4">
 <h6 class="fw-bold text-dark mb-4 pb-2 border-bottom">Quick Actions</h6>
 <div class="row g-3">
 <div class="col-6">
 <router-link to="/student/drives" class="action-card card border text-decoration-none h-100 bg-white">
 <div class="card-body p-3 text-center">
 <i class="bi bi-search fs-3 text-primary mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">Browse Drives</div>
 </div>
 </router-link>
 </div>
 <div class="col-6">
 <router-link to="/student/applications" class="action-card card border text-decoration-none h-100 bg-white">
 <div class="card-body p-3 text-center">
 <i class="bi bi-file-earmark-check fs-3 text-info mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">My Applications</div>
 </div>
 </router-link>
 </div>
 <div class="col-6">
 <router-link to="/student/history" class="action-card card border text-decoration-none h-100 bg-white">
 <div class="card-body p-3 text-center">
 <i class="bi bi-clock-history fs-3 text-success mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">Placement History</div>
 </div>
 </router-link>
 </div>
 <div class="col-6">
 <router-link to="/student/export" class="action-card card border text-decoration-none h-100 bg-white">
 <div class="card-body p-3 text-center">
 <i class="bi bi-download fs-3 text-secondary mb-2 d-block"></i>
 <div class="fw-semibold text-dark small">Export CSV</div>
 </div>
 </router-link>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>

 <!-- Recent Applications & Available Drives -->
 <div class="row g-4 mt-2">
 <!-- My Applications -->
 <div class="col-lg-6">
 <div class="card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-center mb-4 pb-2 border-bottom">
 <h6 class="fw-bold text-dark mb-0">My Applications</h6>
 <router-link to="/student/applications" class="btn btn-sm btn-link text-decoration-none">View All</router-link>
 </div>
 
 <div v-if="applications.length === 0" class="text-muted small">No applications yet.</div>
 <div v-else class="list-group list-group-flush">
 <div v-for="app in applications" :key="app.application_id" class="list-group-item px-0 py-3">
 <div class="d-flex justify-content-between align-items-center">
 <div>
 <h6 class="mb-1 fw-bold">{{ app.company_name }}</h6>
 <div class="text-muted small">{{ app.job_title }}</div>
 </div>
 <span :class="statusBadge(app.status)">
 {{ capitalize(app.status) }}
 </span>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>

 <!-- Available Drives -->
 <div class="col-lg-6">
 <div class="card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-center mb-4 pb-2 border-bottom">
 <h6 class="fw-bold text-dark mb-0">Available Drives</h6>
 <router-link to="/student/drives" class="btn btn-sm btn-link text-decoration-none">View All</router-link>
 </div>
 
 <div v-if="drives.length === 0" class="text-muted small">No available drives at the moment.</div>
 <div v-else class="list-group list-group-flush">
 <div v-for="drive in drives" :key="drive.id" class="list-group-item px-0 py-3">
 <div class="d-flex justify-content-between align-items-center">
 <div>
 <h6 class="mb-1 fw-bold">{{ drive.company_name }}</h6>
 <div class="text-muted small">{{ drive.job_title }}</div>
 </div>
 <router-link :to="`/student/drives/${drive.id}`" class="btn btn-outline-primary btn-sm px-3">View</router-link>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'StudentDashboard',
 data() {
 return {
 stats: {},
 applications: [],
 drives: [],
 loading: true,
 errorMsg: ''
 }
 },
 mounted() {
 this.fetchDashboardData()
 },
 methods: {
 async fetchDashboardData() {
 try {
 const [statsRes, appsRes, drivesRes] = await Promise.all([
 apiClient.get('/student/dashboard'),
 apiClient.get('/student/applications'),
 apiClient.get('/student/drives')
 ])
 this.stats = statsRes.data
 this.applications = appsRes.data
 this.drives = drivesRes.data
 } catch (err) {
 if (err.response?.status !== 401 && err.response?.status !== 422) {
 this.errorMsg = 'Could not load some dashboard data. Please refresh the page.'
 }
 } finally {
 this.loading = false
 }
 },
 statusBadge(status) {
 const map = {
 applied: 'badge bg-secondary',
 shortlisted: 'badge bg-info text-dark',
 selected: 'badge bg-success',
 rejected: 'badge bg-danger'
 }
 return map[status] || 'badge bg-white text-dark'
 },
 capitalize(str) {
 if (!str) return ''
 return str.charAt(0).toUpperCase() + str.slice(1)
 }
 }
}
</script>

<style scoped>
@import url('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css');
</style>
