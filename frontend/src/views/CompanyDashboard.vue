<template>
  <div class="container mt-4">
    <h2>Company Dashboard</h2>
    <p class="text-muted" v-if="stats.company_name">Welcome, <strong>{{ stats.company_name }}</strong></p>

    <div v-if="approvalWarning" class="alert alert-warning mt-3">
      Your account is currently <strong>{{ stats.approval_status }}</strong>. You cannot create placement drives until admin approves your account.
    </div>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-success" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else class="row mt-4">
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-success h-100">
          <div class="card-body">
            <h5 class="card-title">Placement Drives</h5>
            <p class="card-text display-4">{{ stats.total_drives }}</p>
            <router-link to="/company/drives" class="btn btn-light btn-sm">Manage Drives</router-link>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-primary h-100">
          <div class="card-body">
            <h5 class="card-title">Total Applications</h5>
            <p class="card-text display-4">{{ stats.total_applications }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-dark bg-warning h-100">
          <div class="card-body">
            <h5 class="card-title">Pending Review</h5>
            <p class="card-text display-4">{{ stats.pending_applications }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-info h-100">
          <div class="card-body">
            <h5 class="card-title">Shortlisted</h5>
            <p class="card-text display-4">{{ stats.shortlisted }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-dark h-100">
          <div class="card-body">
            <h5 class="card-title">Selected</h5>
            <p class="card-text display-4">{{ stats.selected }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card border-success h-100">
          <div class="card-body d-flex flex-column justify-content-center align-items-center">
            <router-link to="/company/profile" class="btn btn-outline-success w-100 mb-2">View / Edit Profile</router-link>
            <router-link to="/company/drives/create" class="btn btn-success w-100">+ New Drive</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'CompanyDashboard',
  data() {
    return {
      stats: {},
      loading: true
    };
  },
  computed: {
    approvalWarning() {
      return this.stats.approval_status && this.stats.approval_status !== 'approved';
    }
  },
  mounted() {
    this.fetchStats();
  },
  methods: {
    async fetchStats() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/company/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.stats = response.data;
      } catch (error) {
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/company/login');
        } else {
          alert('Failed to load dashboard.');
        }
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
