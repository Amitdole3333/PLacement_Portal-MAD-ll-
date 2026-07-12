<template>
  <div class="container mt-4">
    <h2>Student Dashboard</h2>
    <p class="text-muted" v-if="stats.name">
      Welcome, <strong>{{ stats.name }}</strong>
    </p>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else>
      <!-- Stats Cards -->
      <div class="row mt-3">
        <div class="col-md-3 mb-4">
          <div class="card text-white bg-primary h-100">
            <div class="card-body">
              <h5 class="card-title">Total Applications</h5>
              <p class="card-text display-5">{{ stats.total_applications }}</p>
              <router-link to="/student/applications" class="btn btn-light btn-sm">View All</router-link>
            </div>
          </div>
        </div>

        <div class="col-md-3 mb-4">
          <div class="card text-white bg-info h-100">
            <div class="card-body">
              <h5 class="card-title">Shortlisted</h5>
              <p class="card-text display-5">{{ stats.shortlisted }}</p>
            </div>
          </div>
        </div>

        <div class="col-md-3 mb-4">
          <div class="card text-white bg-success h-100">
            <div class="card-body">
              <h5 class="card-title">Selected</h5>
              <p class="card-text display-5">{{ stats.selected }}</p>
            </div>
          </div>
        </div>

        <div class="col-md-3 mb-4">
          <div class="card text-white bg-danger h-100">
            <div class="card-body">
              <h5 class="card-title">Rejected</h5>
              <p class="card-text display-5">{{ stats.rejected }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Profile Summary + Quick Links -->
      <div class="row mt-2">
        <div class="col-md-6 mb-4">
          <div class="card h-100">
            <div class="card-header"><strong>My Profile</strong></div>
            <div class="card-body">
              <p><strong>Email:</strong> {{ stats.email }}</p>
              <p><strong>Branch:</strong> {{ stats.branch }}</p>
              <p><strong>CGPA:</strong> {{ stats.cgpa }}</p>
              <p><strong>Graduation Year:</strong> {{ stats.year }}</p>
              <p><strong>Phone:</strong> {{ stats.phone || 'Not provided' }}</p>
              <p>
                <strong>Resume:</strong>
                <span v-if="stats.resume" class="text-success ms-2">Uploaded ✓</span>
                <span v-else class="text-warning ms-2">Not uploaded</span>
              </p>
            </div>
            <div class="card-footer">
              <router-link to="/student/profile" class="btn btn-outline-primary btn-sm">Edit Profile</router-link>
            </div>
          </div>
        </div>

        <div class="col-md-6 mb-4">
          <div class="card h-100">
            <div class="card-header"><strong>Quick Links</strong></div>
            <div class="card-body d-flex flex-column gap-2">
              <router-link to="/student/drives" class="btn btn-success">Browse Placement Drives</router-link>
              <router-link to="/student/applications" class="btn btn-outline-primary">My Applications</router-link>
              <router-link to="/student/history" class="btn btn-outline-secondary">Placement History</router-link>
              <router-link to="/student/profile" class="btn btn-outline-dark">Edit Profile / Upload Resume</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'StudentDashboard',
  data() {
    return {
      stats: {},
      loading: true
    };
  },
  mounted() {
    this.fetchDashboard();
  },
  methods: {
    async fetchDashboard() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/student/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.stats = response.data;
      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          this.$router.push('/student/login');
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
