<template>
 <div class="container mt-4">
 <div class="d-flex justify-content-between align-items-center mb-3">
 <h2>Placement History</h2>
 <div>
 <label class="form-label me-2 mb-0">Sort by:</label>
 <select v-model="sort" class="form-select d-inline-block w-auto" @change="fetchHistory">
 <option value="latest">Latest First</option>
 <option value="oldest">Oldest First</option>
 </select>
 </div>
 </div>

 <div v-if="loading" class="text-center my-5">
 <div class="spinner-border text-primary" role="status">
 <span class="visually-hidden">Loading...</span>
 </div>
 </div>

 <div v-else>
 <!-- Selected -->
 <div class="mb-5">
 <h5 class="text-success border-bottom pb-2 mb-3">
 <i class="bi bi-check-circle-fill me-2"></i>Selected
 <span class="badge bg-success ms-2">{{ history.selected.length }}</span>
 </h5>
 <div v-if="history.selected.length === 0" class="text-muted small">No records.</div>
 <div v-else class="row g-3">
 <div class="col-md-6 col-lg-4" v-for="item in history.selected" :key="item.application_id">
 <div class="card border-success h-100 shadow-sm">
 <div class="card-body">
 <h6 class="card-title fw-bold text-dark mb-1">{{ item.company_name }}</h6>
 <p class="card-text text-muted small mb-3">{{ item.job_title }}</p>
 <div class="d-flex justify-content-between align-items-center">
 <small class="text-muted"><i class="bi bi-calendar3 me-1"></i>{{ item.applied_at }}</small>
 <span class="badge bg-success rounded-pill">Selected</span>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>

 <!-- Shortlisted -->
 <div class="mb-5">
 <h5 class="text-info border-bottom pb-2 mb-3">
 <i class="bi bi-list-check me-2"></i>Shortlisted
 <span class="badge bg-info text-dark ms-2">{{ history.shortlisted.length }}</span>
 </h5>
 <div v-if="history.shortlisted.length === 0" class="text-muted small">No records.</div>
 <div v-else class="row g-3">
 <div class="col-md-6 col-lg-4" v-for="item in history.shortlisted" :key="item.application_id">
 <div class="card border-info h-100 shadow-sm">
 <div class="card-body">
 <h6 class="card-title fw-bold text-dark mb-1">{{ item.company_name }}</h6>
 <p class="card-text text-muted small mb-3">{{ item.job_title }}</p>
 <div class="d-flex justify-content-between align-items-center">
 <small class="text-muted"><i class="bi bi-calendar3 me-1"></i>{{ item.applied_at }}</small>
 <span class="badge bg-info text-dark rounded-pill">Shortlisted</span>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>

 <!-- Applied -->
 <div class="mb-5">
 <h5 class="text-secondary border-bottom pb-2 mb-3">
 <i class="bi bi-send-fill me-2"></i>Applied (Pending)
 <span class="badge bg-secondary ms-2">{{ history.applied.length }}</span>
 </h5>
 <div v-if="history.applied.length === 0" class="text-muted small">No records.</div>
 <div v-else class="row g-3">
 <div class="col-md-6 col-lg-4" v-for="item in history.applied" :key="item.application_id">
 <div class="card border-secondary h-100 shadow-sm">
 <div class="card-body">
 <h6 class="card-title fw-bold text-dark mb-1">{{ item.company_name }}</h6>
 <p class="card-text text-muted small mb-3">{{ item.job_title }}</p>
 <div class="d-flex justify-content-between align-items-center">
 <small class="text-muted"><i class="bi bi-calendar3 me-1"></i>{{ item.applied_at }}</small>
 <span class="badge bg-secondary rounded-pill">Applied</span>
 </div>
 </div>
 </div>
 </div>
 </div>
 </div>

 <!-- Rejected -->
 <div class="mb-4">
 <h5 class="text-danger border-bottom pb-2 mb-3">
 <i class="bi bi-x-circle-fill me-2"></i>Rejected
 <span class="badge bg-danger ms-2">{{ history.rejected.length }}</span>
 </h5>
 <div v-if="history.rejected.length === 0" class="text-muted small">No records.</div>
 <div v-else class="row g-3">
 <div class="col-md-6 col-lg-4" v-for="item in history.rejected" :key="item.application_id">
 <div class="card border-danger h-100 shadow-sm">
 <div class="card-body">
 <h6 class="card-title fw-bold text-dark mb-1">{{ item.company_name }}</h6>
 <p class="card-text text-muted small mb-3">{{ item.job_title }}</p>
 <div class="d-flex justify-content-between align-items-center">
 <small class="text-muted"><i class="bi bi-calendar3 me-1"></i>{{ item.applied_at }}</small>
 <span class="badge bg-danger rounded-pill">Rejected</span>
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
import apiClient from '../api';

export default {
 name: 'StudentHistory',
 data() {
 return {
 history: {
 applied: [],
 shortlisted: [],
 selected: [],
 rejected: []
 },
 sort: 'latest',
 loading: true
 };
 },
 mounted() {
 this.fetchHistory();
 },
 methods: {
 async fetchHistory() {
 this.loading = true;
 try {
 const res = await apiClient.get('/student/history', {
 params: { sort: this.sort }
 });
 this.history = res.data;
 } catch (err) {
 if (err.response?.status === 401 || err.response?.status === 403) {
 this.$router.push('/student/login');
 } else {
 alert('Failed to load history.');
 }
 } finally {
 this.loading = false;
 }
 }
 }
};
</script>
