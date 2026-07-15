<template>
 <div class="dashboard-page">
 <div class="page-header border-bottom bg-white">
 <div class="container">
 <div class="py-4">
 <h1 class="page-title mb-0">Company Management</h1>
 <p class="text-muted small mb-0 mt-1">Review, approve, and manage registered companies</p>
 </div>
 </div>
 </div>

 <div class="container py-5">
 <div v-if="loading" class="text-center py-5">
 <div class="spinner-border text-primary" role="status"></div>
 <p class="text-muted small mt-3">Loading companies...</p>
 </div>

 <div v-else>
 <div v-if="statusMsg" class="alert border small mb-4" :class="statusMsgType">
 <i class="bi bi-check-circle-fill me-2" v-if="statusMsgType === 'alert-success'"></i>
 <i class="bi bi-exclamation-triangle-fill me-2" v-else></i>
 {{ statusMsg }}
 </div>

 <div class="card border shadow-sm overflow-hidden">
 <div class="card-header bg-white border-bottom py-3 px-4">
 <div class="d-flex align-items-center justify-content-between">
 <h6 class="fw-bold text-dark mb-0">All Companies</h6>
 <span class="badge bg-white text-dark border">{{ companies.length }} total</span>
 </div>
 </div>
 <div class="table-responsive">
 <table class="table table-hover mb-0 align-middle">
 <thead class="table-light">
 <tr>
 <th class="px-4 py-3 text-muted fw-medium" style="font-size: 0.8rem;">ID</th>
 <th class="py-3 text-muted fw-medium" style="font-size: 0.8rem;">COMPANY</th>
 <th class="py-3 text-muted fw-medium" style="font-size: 0.8rem;">HR EMAIL</th>
 <th class="py-3 text-muted fw-medium" style="font-size: 0.8rem;">STATUS</th>
 <th class="py-3 text-muted fw-medium" style="font-size: 0.8rem;">ACTIONS</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="company in companies" :key="company.id">
 <td class="px-4 text-muted small">{{ company.id }}</td>
 <td>
 <div class="d-flex align-items-center gap-3">
 <div class="company-avatar">{{ company.company_name.charAt(0) }}</div>
 <div>
 <div class="fw-semibold text-dark small">{{ company.company_name }}</div>
 <div class="text-muted" style="font-size: 0.78rem;" v-if="company.is_blacklisted">
 <i class="bi bi-slash-circle-fill text-danger me-1"></i>Blacklisted
 </div>
 </div>
 </div>
 </td>
 <td class="text-muted small">{{ company.hr_email }}</td>
 <td>
 <span class="badge px-3 py-1 fw-medium border"
 :class="getStatusClass(company.approval_status, company.is_blacklisted)">
 {{ company.is_blacklisted ? 'Blacklisted' : company.approval_status }}
 </span>
 </td>
 <td>
 <div class="d-flex gap-2 flex-wrap">
 <button v-if="company.approval_status === 'pending'" class="btn btn-sm btn-success px-3"
 @click="updateStatus(company.id, 'approve')">
 <i class="bi bi-check-lg me-1"></i>Approve
 </button>
 <button v-if="company.approval_status === 'pending'" class="btn btn-sm btn-outline-danger px-3"
 @click="updateStatus(company.id, 'reject')">
 <i class="bi bi-x-lg me-1"></i>Reject
 </button>
 <button v-if="!company.is_blacklisted && company.approval_status === 'approved'" class="btn btn-sm btn-outline-dark px-3"
 @click="updateStatus(company.id, 'blacklist')">
 <i class="bi bi-slash-circle me-1"></i>Blacklist
 </button>
 <button v-if="company.is_blacklisted" class="btn btn-sm btn-outline-warning px-3"
 @click="updateStatus(company.id, 'activate')">
 <i class="bi bi-arrow-counterclockwise me-1"></i>Activate
 </button>
 <button class="btn btn-sm btn-danger px-3"
 @click="deleteCompany(company.id)">
 <i class="bi bi-trash me-1"></i>Delete
 </button>
 </div>
 </td>
 </tr>
 <tr v-if="companies.length === 0">
 <td colspan="5" class="text-center text-muted py-5">
 <i class="bi bi-buildings fs-1 d-block mb-3 opacity-25"></i>
 No companies registered yet.
 </td>
 </tr>
 </tbody>
 </table>
 </div>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'CompanyApproval',
 data() {
 return { companies: [], loading: true, statusMsg: '', statusMsgType: 'alert-success' }
 },
 mounted() { this.fetchCompanies() },
 methods: {
 async fetchCompanies() {
 try {
 const response = await apiClient.get('/admin/companies')
 this.companies = response.data
 } catch (error) {
 if (error.response?.status !== 401 && error.response?.status !== 422) {
 this.showStatus('Failed to load company list. Please refresh.', 'alert-danger')
 }
 } finally {
 this.loading = false
 }
 },
 async updateStatus(id, action) {
 try {
 await apiClient.put(`/admin/company/${id}/${action}`, {})
 const labels = { approve: 'approved', reject: 'rejected', blacklist: 'blacklisted', activate: 'activated' }
 this.showStatus(`Company successfully ${labels[action]}.`, 'alert-success')
 this.fetchCompanies()
 } catch (error) {
 this.showStatus(error.response?.data?.error || `Failed to ${action} company.`, 'alert-danger')
 }
 },
 async deleteCompany(id) {
 if (confirm("Are you sure you want to delete this record?")) {
 try {
 await apiClient.delete(`/admin/company/${id}`)
 this.showStatus('Company deleted successfully.', 'alert-success')
 this.fetchCompanies()
 } catch (error) {
 this.showStatus(error.response?.data?.error || 'Failed to delete company.', 'alert-danger')
 }
 }
 },
 getStatusClass(status, blacklisted) {
 if (blacklisted) return 'bg-danger text-white border-danger-subtle'
 if (status === 'approved') return 'bg-success text-white border-success'
 if (status === 'pending') return 'bg-warning text-dark border-warning'
 if (status === 'rejected') return 'bg-danger text-white border-danger-subtle'
 return 'bg-secondary text-white border-secondary-subtle'
 },
 showStatus(msg, type) {
 this.statusMsg = msg
 this.statusMsgType = type
 setTimeout(() => { this.statusMsg = '' }, 4000)
 }
 }
}
</script>

<style scoped>
@import url('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css');
</style>
