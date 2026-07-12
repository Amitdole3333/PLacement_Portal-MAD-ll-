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
      <div class="mb-4">
        <h5 class="text-success">
          ✓ Selected
          <span class="badge bg-success ms-2">{{ history.selected.length }}</span>
        </h5>
        <div v-if="history.selected.length === 0" class="text-muted small">No records.</div>
        <div v-else class="table-responsive">
          <table class="table table-sm table-bordered">
            <thead class="table-success">
              <tr><th>Company</th><th>Job Title</th><th>Applied On</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in history.selected" :key="item.application_id">
                <td>{{ item.company_name }}</td>
                <td>{{ item.job_title }}</td>
                <td>{{ item.applied_at }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Shortlisted -->
      <div class="mb-4">
        <h5 class="text-info">
          ★ Shortlisted
          <span class="badge bg-info text-dark ms-2">{{ history.shortlisted.length }}</span>
        </h5>
        <div v-if="history.shortlisted.length === 0" class="text-muted small">No records.</div>
        <div v-else class="table-responsive">
          <table class="table table-sm table-bordered">
            <thead class="table-info">
              <tr><th>Company</th><th>Job Title</th><th>Applied On</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in history.shortlisted" :key="item.application_id">
                <td>{{ item.company_name }}</td>
                <td>{{ item.job_title }}</td>
                <td>{{ item.applied_at }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Applied -->
      <div class="mb-4">
        <h5 class="text-secondary">
          ⏳ Applied (Pending)
          <span class="badge bg-secondary ms-2">{{ history.applied.length }}</span>
        </h5>
        <div v-if="history.applied.length === 0" class="text-muted small">No records.</div>
        <div v-else class="table-responsive">
          <table class="table table-sm table-bordered">
            <thead class="table-secondary">
              <tr><th>Company</th><th>Job Title</th><th>Applied On</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in history.applied" :key="item.application_id">
                <td>{{ item.company_name }}</td>
                <td>{{ item.job_title }}</td>
                <td>{{ item.applied_at }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Rejected -->
      <div class="mb-4">
        <h5 class="text-danger">
          ✗ Rejected
          <span class="badge bg-danger ms-2">{{ history.rejected.length }}</span>
        </h5>
        <div v-if="history.rejected.length === 0" class="text-muted small">No records.</div>
        <div v-else class="table-responsive">
          <table class="table table-sm table-bordered">
            <thead class="table-danger">
              <tr><th>Company</th><th>Job Title</th><th>Applied On</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in history.rejected" :key="item.application_id">
                <td>{{ item.company_name }}</td>
                <td>{{ item.job_title }}</td>
                <td>{{ item.applied_at }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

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
        const token = localStorage.getItem('token');
        const res = await axios.get('http://localhost:5000/api/student/history', {
          headers: { Authorization: `Bearer ${token}` },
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
