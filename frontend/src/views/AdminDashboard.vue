<template>
 <div class="dashboard-page">
 <!-- Page Header -->
 <div class="page-header border-bottom bg-white">
 <div class="container">
 <div class="d-flex align-items-center justify-content-between py-4">
 <div>
 <h1 class="page-title mb-0">Admin Dashboard</h1>
 <p class="text-muted small mb-0 mt-1">Placement Cell — System Overview</p>
 </div>
 <div class="d-flex gap-2">
 <router-link to="/admin/companies" class="btn btn-outline-dark btn-sm px-3">
 <i class="bi bi-buildings me-1"></i> Manage Companies
 </router-link>
 <router-link to="/admin/drives" class="btn btn-primary btn-sm px-3">
 <i class="bi bi-briefcase me-1"></i> Manage Drives
 </router-link>
 </div>
 </div>
 </div>
 </div>

 <div class="container py-5">
 <!-- Loading -->
 <div v-if="loading" class="text-center py-5">
 <div class="spinner-border text-primary" role="status">
 <span class="visually-hidden">Loading...</span>
 </div>
 <p class="text-muted small mt-3">Loading dashboard...</p>
 </div>

 <div v-else>
 <!-- Alert if any -->
 <div v-if="errorMsg" class="alert alert-warning small border mb-4">
 <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ errorMsg }}
 </div>

 <!-- Stats Grid -->
 <div class="row g-4 mb-5">
 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-primary text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-people-fill"></i></div>
 <span class="badge bg-primary text-white border border-primary small">Students</span>
 </div>
 <div class="stat-value">{{ stats.total_students ?? '—' }}</div>
 <div class="stat-label">Registered Students</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-success text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-buildings-fill"></i></div>
 <span class="badge bg-success text-white border border-success small">Companies</span>
 </div>
 <div class="stat-value">{{ stats.total_companies ?? '—' }}</div>
 <div class="stat-label">Registered Companies</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-info text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-briefcase-fill"></i></div>
 <span class="badge bg-info text-white border border-info-subtle small">Drives</span>
 </div>
 <div class="stat-value">{{ stats.total_drives ?? '—' }}</div>
 <div class="stat-label">Placement Drives</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100 border-warning">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-warning text-dark p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-clock-fill"></i></div>
 <span class="badge bg-warning text-dark border border-warning small">Pending</span>
 </div>
 <div class="stat-value text-warning">{{ stats.pending_companies ?? '—' }}</div>
 <div class="stat-label">Companies Awaiting Approval</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-warning text-dark p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-hourglass-split"></i></div>
 <span class="badge bg-warning text-dark border border-warning small">Pending</span>
 </div>
 <div class="stat-value text-warning">{{ stats.pending_drives ?? '—' }}</div>
 <div class="stat-label">Drives Awaiting Approval</div>
 </div>
 </div>
 </div>

 <div class="col-sm-6 col-lg-4">
 <div class="stat-card card border shadow-sm h-100">
 <div class="card-body p-4">
 <div class="d-flex justify-content-between align-items-start mb-3">
 <div class="stat-icon bg-secondary text-white p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-file-earmark-text-fill"></i></div>
 <span class="badge bg-secondary text-white border border-secondary-subtle small">Total</span>
 </div>
 <div class="stat-value">{{ stats.total_applications ?? '—' }}</div>
 <div class="stat-label">Total Applications</div>
 </div>
 </div>
 </div>
 </div>

 <!-- Quick Actions -->
 <h5 class="fw-bold text-dark mb-3">Quick Actions</h5>
 <div class="row g-3">
 <div class="col-sm-6 col-md-3">
 <router-link to="/admin/companies" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-primary text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-building-check fs-4"></i></div>
 <div class="fw-semibold text-dark small">Company Approvals</div>
 <div class="text-muted" style="font-size: 0.8rem;">Review and approve companies</div>
 </div>
 </router-link>
 </div>
 <div class="col-sm-6 col-md-3">
 <router-link to="/admin/drives" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-info text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-briefcase-fill fs-4"></i></div>
 <div class="fw-semibold text-dark small">Drive Approvals</div>
 <div class="text-muted" style="font-size: 0.8rem;">Review placement drives</div>
 </div>
 </router-link>
 </div>
 <div class="col-sm-6 col-md-3">
 <router-link to="/admin/students" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-success text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-people fs-4"></i></div>
 <div class="fw-semibold text-dark small">Student Management</div>
 <div class="text-muted" style="font-size: 0.8rem;">View and manage students</div>
 </div>
 </router-link>
 </div>
 <div class="col-sm-6 col-md-3">
 <router-link to="/admin/search" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-secondary text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-search fs-4"></i></div>
 <div class="fw-semibold text-dark small">Global Search</div>
 <div class="text-muted" style="font-size: 0.8rem;">Search students & companies</div>
 </div>
 </router-link>
 </div>
 <div class="col-sm-6 col-md-3">
 <div @click="downloadReport" style="cursor:pointer;" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-primary text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-download fs-4"></i></div>
 <div class="fw-semibold text-dark small">Monthly Report</div>
 <div class="text-muted" style="font-size: 0.8rem;">Download the latest report</div>
 </div>
 </div>
 </div>
 <div class="col-sm-6 col-md-3">
 <div @click="generateReminders" style="cursor:pointer;" class="action-card card border shadow-sm text-decoration-none h-100">
 <div class="card-body p-4 text-center">
 <div class="action-icon bg-info text-white mx-auto mb-3 p-3 d-inline-flex align-items-center justify-content-center"><i class="bi bi-bell fs-4"></i></div>
 <div class="fw-semibold text-dark small">Today's Reminders</div>
 <div class="text-muted" style="font-size: 0.8rem;">Generate daily reminders</div>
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
 name: 'AdminDashboard',
 data() {
 return { stats: {}, loading: true, errorMsg: '' }
 },
 mounted() { this.fetchStats() },
 methods: {
 async fetchStats() {
 try {
 const response = await apiClient.get('/admin/dashboard')
 this.stats = response.data
 } catch (error) {
 if (error.response?.status === 403) {
 this.errorMsg = 'Access denied. Admin role required.'
 } else if (error.response?.status !== 401 && error.response?.status !== 422) {
 this.errorMsg = 'Could not load dashboard statistics. Please refresh the page.'
 }
 } finally {
 this.loading = false
 }
 },
 async generateReport() {
 try {
 const response = await apiClient.post('/admin/report/monthly')
 alert(response.data.message)
 } catch (error) {
 alert(error.response?.data?.error || 'Failed to generate report')
 }
 },
 async downloadReport() {
 try {
 const response = await apiClient.get('/admin/report/download', {
 responseType: 'blob'
 });
 const url = window.URL.createObjectURL(new Blob([response.data]));
 const link = document.createElement('a');
 link.href = url;
 
 let filename = 'monthly_report.html';
 const disposition = response.headers['content-disposition'];
 if (disposition && disposition.indexOf('attachment') !== -1) {
 const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
 const matches = filenameRegex.exec(disposition);
 if (matches != null && matches[1]) { 
 filename = matches[1].replace(/['"]/g, '');
 }
 }
 
 link.setAttribute('download', filename);
 document.body.appendChild(link);
 link.click();
 link.remove();
 window.URL.revokeObjectURL(url);
 } catch (error) {
 if (error.response?.status === 404) {
 alert('No reports found. Please generate one first.');
 } else {
 alert('Failed to download report.');
 }
 }
 },
 async generateReminders() {
 try {
 const response = await apiClient.post('/admin/reminder/run')
 alert(response.data.message)
 } catch (error) {
 alert(error.response?.data?.error || 'Failed to trigger reminders')
 }
 }
 }
}
</script>

<style scoped>
@import url('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css');
</style>
