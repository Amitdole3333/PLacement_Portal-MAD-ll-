<template>
  <div class="container mt-4">
    <h2>Admin Dashboard</h2>
    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>
    <div v-else class="row mt-4">
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-primary h-100">
          <div class="card-body">
            <h5 class="card-title">Total Students</h5>
            <p class="card-text display-4">{{ stats.total_students }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-success h-100">
          <div class="card-body">
            <h5 class="card-title">Total Companies</h5>
            <p class="card-text display-4">{{ stats.total_companies }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-info h-100">
          <div class="card-body">
            <h5 class="card-title">Placement Drives</h5>
            <p class="card-text display-4">{{ stats.total_drives }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-dark bg-warning h-100">
          <div class="card-body">
            <h5 class="card-title">Pending Companies</h5>
            <p class="card-text display-4">{{ stats.pending_companies }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-dark bg-warning h-100">
          <div class="card-body">
            <h5 class="card-title">Pending Drives</h5>
            <p class="card-text display-4">{{ stats.pending_drives }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4 mb-4">
        <div class="card text-white bg-secondary h-100">
          <div class="card-body">
            <h5 class="card-title">Total Applications</h5>
            <p class="card-text display-4">{{ stats.total_applications }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'AdminDashboard',
  data() {
    return {
      stats: {},
      loading: true
    };
  },
  mounted() {
    this.fetchStats();
  },
  methods: {
    async fetchStats() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/admin/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.stats = response.data;
      } catch (error) {
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/admin/login');
        } else {
          alert('Failed to load dashboard statistics.');
        }
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
