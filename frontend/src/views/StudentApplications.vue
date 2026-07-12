<template>
  <div class="container mt-4">
    <h2>My Applications</h2>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else-if="applications.length === 0" class="alert alert-info mt-3">
      You haven't applied to any placement drives yet.
      <router-link to="/student/drives" class="ms-2">Browse Drives</router-link>
    </div>

    <div v-else>
      <p class="text-muted">Total: {{ applications.length }} application(s)</p>
      <div class="table-responsive">
        <table class="table table-hover table-bordered align-middle">
          <thead class="table-dark">
            <tr>
              <th>#</th>
              <th>Company</th>
              <th>Job Title</th>
              <th>Applied On</th>
              <th>Interview Date</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(app, index) in applications" :key="app.application_id">
              <td>{{ index + 1 }}</td>
              <td>{{ app.company_name }}</td>
              <td>{{ app.job_title }}</td>
              <td>{{ app.applied_at }}</td>
              <td>
                <span v-if="app.interview_date" class="text-primary fw-bold">{{ app.interview_date }}</span>
                <span v-else class="text-muted">N/A</span>
              </td>
              <td>
                <span :class="statusBadge(app.status)">
                  {{ app.status.charAt(0).toUpperCase() + app.status.slice(1) }}
                </span>
              </td>
              <td>
                <router-link :to="`/student/drives/${app.drive_id}`" class="btn btn-outline-primary btn-sm">
                  View Drive
                </router-link>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'StudentApplications',
  data() {
    return {
      applications: [],
      loading: true
    };
  },
  mounted() {
    this.fetchApplications();
  },
  methods: {
    async fetchApplications() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('http://localhost:5000/api/student/applications', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.applications = res.data;
      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          this.$router.push('/student/login');
        } else {
          alert('Failed to load applications.');
        }
      } finally {
        this.loading = false;
      }
    },

    statusBadge(status) {
      const map = {
        applied: 'badge bg-secondary',
        shortlisted: 'badge bg-info text-dark',
        selected: 'badge bg-success',
        rejected: 'badge bg-danger'
      };
      return map[status] || 'badge bg-light text-dark';
    }
  }
};
</script>
