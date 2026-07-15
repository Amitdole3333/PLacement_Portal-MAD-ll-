<template>
 <div class="container mt-4">
 <div class="d-flex justify-content-between align-items-center mb-4">
 <h2>Global Search</h2>
 <router-link to="/admin/dashboard" class="btn btn-outline-secondary">
 <i class="bi bi-arrow-left me-1"></i> Back to Dashboard
 </router-link>
 </div>

 <div class="card border shadow-sm mb-4">
 <div class="card-body">
 <div class="input-group">
 <input type="text" v-model="searchQuery" class="form-control form-control-lg" placeholder="Search students by name or email, or companies by name or email..." @keyup.enter="performSearch">
 <button class="btn btn-primary px-4" @click="performSearch" :disabled="loading">
 <span v-if="loading" class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
 <i v-else class="bi bi-search"></i> Search
 </button>
 </div>
 <div v-if="errorMsg" class="text-danger mt-2 small">{{ errorMsg }}</div>
 </div>
 </div>

 <div v-if="hasSearched">
 <div class="row">
 <!-- Students Results -->
 <div class="col-md-6 mb-4">
 <div class="card border shadow-sm h-100">
 <div class="card-header bg-white border-bottom-0 pt-4 pb-0">
 <h5 class="mb-0"><i class="bi bi-people text-success me-2"></i>Students ({{ students.length }})</h5>
 </div>
 <div class="card-body">
 <ul class="list-group list-group-flush" v-if="students.length > 0">
 <li class="list-group-item px-0" v-for="student in students" :key="'s'+student.id">
 <strong>{{ student.name }}</strong> <br>
 <span class="text-muted small">{{ student.email }}</span>
 </li>
 </ul>
 <div v-else class="text-muted mt-2">No students found.</div>
 </div>
 </div>
 </div>

 <!-- Companies Results -->
 <div class="col-md-6 mb-4">
 <div class="card border shadow-sm h-100">
 <div class="card-header bg-white border-bottom-0 pt-4 pb-0">
 <h5 class="mb-0"><i class="bi bi-buildings text-primary me-2"></i>Companies ({{ companies.length }})</h5>
 </div>
 <div class="card-body">
 <ul class="list-group list-group-flush" v-if="companies.length > 0">
 <li class="list-group-item px-0" v-for="company in companies" :key="'c'+company.id">
 <strong>{{ company.company_name }}</strong> <br>
 <span class="text-muted small">{{ company.email }}</span>
 </li>
 </ul>
 <div v-else class="text-muted mt-2">No companies found.</div>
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
 name: 'AdminSearch',
 data() {
 return {
 searchQuery: '',
 students: [],
 companies: [],
 loading: false,
 hasSearched: false,
 errorMsg: ''
 }
 },
 methods: {
 async performSearch() {
 if (!this.searchQuery.trim()) {
 this.errorMsg = 'Please enter a search term'
 return
 }
 this.errorMsg = ''
 this.loading = true
 
 try {
 const response = await apiClient.get(`/admin/search?q=${encodeURIComponent(this.searchQuery.trim())}`)
 this.students = response.data.students || []
 this.companies = response.data.companies || []
 this.hasSearched = true
 } catch (error) {
 this.errorMsg = error.response?.data?.error || 'Search failed. Please try again.'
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
