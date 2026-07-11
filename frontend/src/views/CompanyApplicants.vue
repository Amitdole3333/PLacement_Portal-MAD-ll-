<template>
  <div class="container mt-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <div>
        <h2>Applicants</h2>
        <p class="text-muted mb-0">Drive ID: {{ driveId }}</p>
      </div>
      <router-link to="/company/drives" class="btn btn-outline-secondary">← Back to Drives</router-link>
    </div>

    <div v-if="message" class="alert" :class="messageType">{{ message }}</div>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-success" role="status"></div>
    </div>

    <div v-else>
      <table class="table table-hover table-bordered">
        <thead class="table-dark">
          <tr>
            <th>#</th>
            <th>Name</th>
            <th>Email</th>
            <th>Branch</th>
            <th>CGPA</th>
            <th>Year</th>
            <th>Phone</th>
            <th>Resume</th>
            <th>Status</th>
            <th>Applied At</th>
            <th>Update</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="app in applicants" :key="app.application_id">
            <td>{{ app.application_id }}</td>
            <td>{{ app.name }}</td>
            <td>{{ app.email }}</td>
            <td>{{ app.branch }}</td>
            <td>{{ app.cgpa }}</td>
            <td>{{ app.year }}</td>
            <td>{{ app.phone || '-' }}</td>
            <td>
              <a v-if="app.resume" :href="'http://localhost:5000/uploads/' + app.resume" target="_blank" class="btn btn-sm btn-outline-primary">View</a>
              <span v-else class="text-muted">—</span>
            </td>
            <td>
              <span class="badge" :class="statusBadgeClass(app.status)">{{ app.status }}</span>
            </td>
            <td>{{ app.applied_at }}</td>
            <td>
              <select class="form-select form-select-sm" style="min-width: 130px;"
                :disabled="!getValidTransitions(app.status).length"
                @change="updateStatus(app.application_id, $event.target.value, app)">
                <option value="">-- change --</option>
                <option v-for="s in getValidTransitions(app.status)" :key="s" :value="s">
                  {{ s }}
                </option>
              </select>
            </td>
          </tr>
          <tr v-if="applicants.length === 0">
            <td colspan="11" class="text-center text-muted">No applications yet for this drive.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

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
        const token = localStorage.getItem('token');
        const response = await axios.get(`http://localhost:5000/api/company/drives/${this.driveId}/applicants`, {
          headers: { Authorization: `Bearer ${token}` }
        });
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
    getValidTransitions(currentStatus) {
      const transitions = {
        applied: ['shortlisted'],
        shortlisted: ['selected', 'rejected'],
        selected: [],
        rejected: []
      };
      return transitions[currentStatus] || [];
    },
    async updateStatus(appId, newStatus, app) {
      if (!newStatus) return;
      try {
        const token = localStorage.getItem('token');
        await axios.put(`http://localhost:5000/api/company/applications/${appId}/status`,
          { status: newStatus },
          { headers: { Authorization: `Bearer ${token}` } }
        );
        // update locally so table refreshes without a full reload
        app.status = newStatus;
        this.showMessage(`Application status updated to "${newStatus}"`, 'alert-success');
      } catch (error) {
        this.showMessage(error.response?.data?.error || 'Failed to update status.', 'alert-danger');
      }
    },
    statusBadgeClass(status) {
      if (status === 'applied') return 'bg-primary';
      if (status === 'shortlisted') return 'bg-info text-dark';
      if (status === 'selected') return 'bg-success';
      if (status === 'rejected') return 'bg-danger';
      return 'bg-secondary';
    },
    showMessage(msg, type) {
      this.message = msg;
      this.messageType = type;
      setTimeout(() => { this.message = ''; }, 4000);
    }
  }
};
</script>
