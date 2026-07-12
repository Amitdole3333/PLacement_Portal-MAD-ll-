<template>
  <div class="container mt-4">
    <button class="btn btn-outline-secondary btn-sm mb-3" @click="$router.back()">← Back</button>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else-if="!drive" class="alert alert-danger">
      Drive not found or no longer available.
    </div>

    <div v-else>
      <div class="card">
        <div class="card-header d-flex justify-content-between align-items-center">
          <h4 class="mb-0">{{ drive.job_title }}</h4>
          <span class="badge bg-success">Open</span>
        </div>

        <div class="card-body">
          <h6 class="text-muted mb-3">{{ drive.company_name }}</h6>

          <div class="row">
            <div class="col-md-8">
              <h6>Job Description</h6>
              <p class="text-secondary">{{ drive.job_description }}</p>
            </div>

            <div class="col-md-4">
              <div class="card bg-light">
                <div class="card-body">
                  <h6 class="card-title">Eligibility Criteria</h6>
                  <ul class="list-unstyled mb-0">
                    <li class="mb-2">
                      <strong>Branch:</strong> {{ drive.eligible_branch }}
                    </li>
                    <li class="mb-2">
                      <strong>Min CGPA:</strong> {{ drive.minimum_cgpa }}
                    </li>
                    <li class="mb-2">
                      <strong>Graduation Year:</strong> {{ drive.eligible_year }}
                    </li>
                    <li>
                      <strong>Deadline:</strong>
                      <span class="text-danger">{{ drive.application_deadline }}</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>

          <!-- Eligibility status for this student -->
          <div class="mt-3">
            <div v-if="drive.already_applied" class="alert alert-secondary">
              ✓ You have already applied to this drive.
            </div>
            <div v-else-if="drive.is_eligible" class="alert alert-success">
              ✓ You are eligible to apply for this drive.
            </div>
            <div v-else class="alert alert-warning">
              ✗ You do not meet the eligibility criteria for this drive.
            </div>
          </div>
        </div>

        <div class="card-footer">
          <button
            v-if="!drive.already_applied && drive.is_eligible"
            class="btn btn-success"
            @click="apply"
            :disabled="applying"
          >
            <span v-if="applying" class="spinner-border spinner-border-sm me-2" role="status"></span>
            Apply Now
          </button>
          <span v-else-if="drive.already_applied" class="text-muted">Application submitted</span>
          <router-link to="/student/drives" class="btn btn-outline-secondary ms-2">Back to Drives</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'StudentDriveDetail',
  data() {
    return {
      drive: null,
      loading: true,
      applying: false
    };
  },
  mounted() {
    this.fetchDrive();
  },
  methods: {
    async fetchDrive() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get(
          `http://localhost:5000/api/student/drives/${this.$route.params.driveId}`,
          { headers: { Authorization: `Bearer ${token}` } }
        );
        this.drive = res.data;
      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          this.$router.push('/student/login');
        }
        // drive not found or not available — leave drive as null
      } finally {
        this.loading = false;
      }
    },

    async apply() {
      if (!confirm('Confirm your application for this drive?')) return;
      this.applying = true;
      try {
        const token = localStorage.getItem('token');
        const res = await axios.post(
          `http://localhost:5000/api/student/drives/${this.drive.id}/apply`,
          {},
          { headers: { Authorization: `Bearer ${token}` } }
        );
        alert(res.data.message);
        this.drive.already_applied = true;
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to apply.');
      } finally {
        this.applying = false;
      }
    }
  }
};
</script>
