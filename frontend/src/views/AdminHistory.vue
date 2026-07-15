<template>
 <div class="container mt-4">
 <h2>Placement History</h2>
 
 <div v-if="loading" class="text-center my-5">
 <div class="spinner-border text-primary" role="status">
 <span class="visually-hidden">Loading...</span>
 </div>
 </div>

 <div v-else-if="history.length === 0" class="alert alert-info mt-3">
 No placement history available.
 </div>

 <div v-else>
 <p class="text-muted">Total records: {{ history.length }}</p>
 <div class="table-responsive">
 <table class="table table-hover table-bordered align-middle">
 <thead class="table-dark">
 <tr>
 <th>#</th>
 <th>Student</th>
 <th>Company</th>
 <th>Job Title</th>
 <th>Applied On</th>
 <th>Status</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="(record, index) in history" :key="record.id">
 <td>{{ index + 1 }}</td>
 <td>
 <div>{{ record.student_name }}</div>
 <div class="small text-muted">{{ record.student_email }}</div>
 </td>
 <td>{{ record.company_name }}</td>
 <td>{{ record.job_title }}</td>
 <td>{{ record.applied_at }}</td>
 <td>
 <span :class="statusBadge(record.status)">
 {{ capitalize(record.status) }}
 </span>
 </td>
 </tr>
 </tbody>
 </table>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api'

export default {
 name: 'AdminHistory',
 data() {
 return {
 history: [],
 loading: true
 }
 },
 mounted() {
 this.fetchHistory()
 },
 methods: {
 async fetchHistory() {
 try {
 const res = await apiClient.get('/admin/history')
 this.history = res.data
 } catch (err) {
 if (err.response?.status === 401 || err.response?.status === 403) {
 this.$router.push('/admin/login')
 } else {
 alert('Failed to load placement history.')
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
