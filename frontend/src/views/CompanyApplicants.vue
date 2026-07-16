<template>
 <div class="container-fluid px-4 mt-4">
 <!-- Page Header -->
 <div class="d-flex justify-content-between align-items-center mb-4">
 <div>
 <h4 class="fw-bold mb-1">Applicants</h4>
 <p class="text-muted small mb-0">
 <i class="bi bi-megaphone me-1"></i>Drive ID: {{ driveId }}
 </p>
 </div>
 <router-link to="/company/drives" class="btn btn-outline-secondary btn-sm">
 <i class="bi bi-arrow-left me-1"></i>Back to Drives
 </router-link>
 </div>

 <!-- Alert -->
 <div v-if="message" class="alert border py-2 small" :class="messageType" role="alert">
 <i class="bi bi-info-circle-fill me-2"></i>{{ message }}
 </div>

 <!-- Loader -->
 <div v-if="loading" class="text-center py-5">
 <div class="spinner-border text-success" role="status">
 <span class="visually-hidden">Loading...</span>
 </div>
 <p class="text-muted small mt-3">Loading applicants...</p>
 </div>

 <!-- Table -->
 <div v-else class="card border shadow-sm">
 <div class="card-header bg-white border-bottom py-3 px-4 d-flex justify-content-between align-items-center">
 <span class="fw-semibold text-dark">All Applicants</span>
 <span class="badge bg-white text-dark border">{{ applicants.length }} total</span>
 </div>
 <div class="table-responsive">
 <table class="table table-hover align-middle mb-0">
 <thead class="table-light">
 <tr>
 <th class="px-4 py-3 text-muted fw-medium" style="font-size:0.8rem;">APPLICANT</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">EMAIL</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">BRANCH</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">CGPA</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">GRAD YEAR</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">PHONE</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">RESUME</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">APPLIED ON</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">STATUS</th>
 <th class="py-3 text-muted fw-medium" style="font-size:0.8rem;">UPDATE STATUS</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="app in applicants" :key="app.application_id">
 <!-- Applicant Name -->
 <td class="px-4 fw-semibold text-dark small">{{ app.name }}</td>

 <!-- Email -->
 <td class="text-muted small">{{ app.email }}</td>

 <!-- Branch -->
 <td class="small">{{ app.branch }}</td>

 <!-- CGPA -->
 <td class="small">{{ app.cgpa }}</td>

 <!-- Graduation Year -->
 <td class="small">{{ app.year }}</td>

 <!-- Phone -->
 <td class="small">{{ app.phone || '—' }}</td>

 <!-- Resume — uses the authenticated API endpoint -->
 <td>
 <a
 v-if="app.resume"
 :href="getResumeUrl(app.resume)"
 target="_blank"
 class="btn btn-sm btn-outline-primary px-3"
 >
 <i class="bi bi-file-earmark-text me-1"></i>View Resume
 </a>
 <span v-else class="badge bg-secondary">No Resume Uploaded</span>
 </td>

 <!-- Applied On -->
 <td class="small text-nowrap">
 <div>{{ formatDate(app.applied_at) }}</div>
 <div class="text-muted" style="font-size:0.75rem;">{{ formatTime(app.applied_at) }}</div>
 </td>

 <!-- Status Badge -->
 <td>
 <span class="badge rounded-pill px-3 py-1 fw-medium" :class="statusBadgeClass(app.status)">
 {{ capitalize(app.status) }}
 </span>
 </td>

 <!-- Update Status -->
 <td>
 <select
 class="form-select form-select-sm"
 style="min-width: 140px;"
 @change="updateStatus(app.application_id, $event.target.value, app)"
 >
 <option value="">— Change —</option>
 <option v-for="s in getValidTransitions()" :key="s" :value="s">
 {{ capitalize(s) }}
 </option>
 </select>
 </td>
 </tr>

 <!-- Empty State -->
 <tr v-if="applicants.length === 0">
 <td colspan="10" class="text-center text-muted py-5">
 <i class="bi bi-people fs-2 d-block mb-2 opacity-25"></i>
 No applications received for this drive yet.
 </td>
 </tr>
 </tbody>
 </table>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api';

export default {
 name: 'CompanyApplicants',
 data() {
 return {
 applicants: [],
 loading: true,
 message: '',
 messageType: 'alert-success'
 };
 },
 computed: {
 driveId() {
 return this.$route.params.driveId;
 }
 },
 mounted() {
 this.fetchApplicants();
 },
 methods: {
 async fetchApplicants() {
 try {
 const response = await apiClient.get(`/company/drives/${this.driveId}/applicants`);
 this.applicants = response.data;
 } catch (error) {
 if (error.response?.status === 401 || error.response?.status === 403) {
 this.$router.push('/company/login');
 } else {
 this.showMessage('Failed to load applicants.', 'alert-danger');
 }
 } finally {
 this.loading = false;
 }
 },
 getResumeUrl(filename) {
 // Use the authenticated API endpoint; pass token as query param since this is an <a> href (not axios)
 const token = localStorage.getItem('token');
 return `http://localhost:5000/api/student/resume/${encodeURIComponent(filename)}?token=${encodeURIComponent(token || '')}`;
 },
 getValidTransitions() {
 return ['shortlisted', 'selected', 'rejected'];
 },
 async updateStatus(appId, newStatus, app) {
 if (!newStatus) return;

 let payload = { status: newStatus };
 if (newStatus === 'shortlisted') {
 const date = prompt('Enter interview date (YYYY-MM-DD):');
 if (!date) {
 return;
 }
 if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
 this.showMessage('Invalid date format. Please use YYYY-MM-DD', 'alert-danger');
 return;
 }
 const today = new Date().toISOString().split('T')[0];
 if (date < today) {
 this.showMessage('Interview date cannot be in the past.', 'alert-danger');
 return;
 }
 payload.interview_date = date;
 }

 try {
 await apiClient.put(`/company/applications/${appId}/status`, payload);
 app.status = newStatus;
 if (payload.interview_date) {
 app.interview_date = payload.interview_date;
 }
 this.showMessage(`Application status updated to "${newStatus}"`, 'alert-success');
 } catch (error) {
 this.showMessage(error.response?.data?.error || 'Failed to update status.', 'alert-danger');
 }
 },
 statusBadgeClass(status) {
 if (status === 'applied') return 'bg-secondary';
 if (status === 'shortlisted') return 'bg-primary';
 if (status === 'selected') return 'bg-success';
 if (status === 'rejected') return 'bg-danger';
 return 'bg-secondary';
 },
 capitalize(str) {
 if (!str) return '';
 return str.charAt(0).toUpperCase() + str.slice(1);
 },
 formatDate(datetimeStr) {
 if (!datetimeStr) return '—';
 const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
 const d = new Date(datetimeStr.replace(' ', 'T'));
 if (isNaN(d)) return datetimeStr;
 return `${d.getDate()} ${months[d.getMonth()]} ${d.getFullYear()}`;
 },
 formatTime(datetimeStr) {
 if (!datetimeStr) return '';
 const d = new Date(datetimeStr.replace(' ', 'T'));
 if (isNaN(d)) return '';
 let hours = d.getHours();
 const minutes = String(d.getMinutes()).padStart(2, '0');
 const ampm = hours >= 12 ? 'PM' : 'AM';
 hours = hours % 12 || 12;
 return `${hours}:${minutes} ${ampm}`;
 },
 showMessage(msg, type) {
 this.message = msg;
 this.messageType = type;
 setTimeout(() => { this.message = ''; }, 4000);
 }
 }
};
</script>
