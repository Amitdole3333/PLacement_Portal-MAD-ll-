<template>
  <div class="container mt-4">
    <h2>Available Placement Drives</h2>

    <!-- Search & Filters -->
    <div class="card mb-4 mt-3">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <input
              v-model="filters.search"
              type="text"
              class="form-control"
              placeholder="Search by job title or company..."
              @input="fetchDrives"
            />
          </div>
          <div class="col-md-3">
            <select v-model="filters.branch" class="form-select" @change="fetchDrives">
              <option value="">All Branches</option>
              <option>Computer Science</option>
              <option>Information Technology</option>
              <option>Electronics</option>
              <option>Mechanical</option>
              <option>Civil</option>
              <option>Electrical</option>
              <option>Chemical</option>
            </select>
          </div>
          <div class="col-md-2">
            <input
              v-model="filters.year"
              type="number"
              class="form-control"
              placeholder="Grad Year"
              @change="fetchDrives"
            />
          </div>
          <div class="col-md-2">
            <input
              v-model="filters.min_cgpa"
              type="number"
              step="0.1"
              class="form-control"
              placeholder="Min CGPA"
              @change="fetchDrives"
            />
          </div>
          <div class="col-md-1">
            <button class="btn btn-outline-secondary w-100" @click="clearFilters">Clear</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-success" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else-if="drives.length === 0" class="alert alert-info">
      No placement drives found matching your criteria.
    </div>

    <div v-else>
      <p class="text-muted">Showing {{ drives.length }} drive(s)</p>
      <div class="row">
        <div class="col-md-6 mb-4" v-for="drive in drives" :key="drive.id">
          <div class="card h-100" :class="{'border-success': drive.is_eligible, 'border-secondary': !drive.is_eligible}">
            <div class="card-header d-flex justify-content-between align-items-center">
              <strong>{{ drive.company_name }}</strong>
              <span v-if="drive.already_applied" class="badge bg-secondary">Applied</span>
              <span v-else-if="drive.is_eligible" class="badge bg-success">Eligible</span>
              <span v-else class="badge bg-warning text-dark">Not Eligible</span>
            </div>
            <div class="card-body">
              <h5 class="card-title">{{ drive.job_title }}</h5>
              <p class="card-text text-muted small">{{ truncate(drive.job_description, 100) }}</p>
              <ul class="list-unstyled small mb-0">
                <li><strong>Branch:</strong> {{ drive.eligible_branch }}</li>
                <li><strong>Min CGPA:</strong> {{ drive.minimum_cgpa }}</li>
                <li><strong>Grad Year:</strong> {{ drive.eligible_year }}</li>
                <li><strong>Deadline:</strong> {{ drive.application_deadline }}</li>
              </ul>
            </div>
            <div class="card-footer">
              <router-link :to="`/student/drives/${drive.id}`" class="btn btn-outline-primary btn-sm me-2">
                View Details
              </router-link>
              <button
                v-if="!drive.already_applied && drive.is_eligible"
                class="btn btn-success btn-sm"
                @click="applyNow(drive.id)"
                :disabled="applying === drive.id"
              >
                <span v-if="applying === drive.id" class="spinner-border spinner-border-sm me-1"></span>
                Apply Now
              </button>
              <span v-else-if="drive.already_applied" class="text-muted small ms-2">Already applied</span>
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
  name: 'StudentDrives',
  data() {
    return {
      drives: [],
      loading: true,
      applying: null,
      filters: {
        search: '',
        branch: '',
        year: '',
        min_cgpa: ''
      }
    };
  },
  mounted() {
    this.fetchDrives();
  },
  methods: {
    async fetchDrives() {
      this.loading = true;
      try {
        const token = localStorage.getItem('token');
        const params = {};
        if (this.filters.search) params.search = this.filters.search;
        if (this.filters.branch) params.branch = this.filters.branch;
        if (this.filters.year) params.year = this.filters.year;
        if (this.filters.min_cgpa) params.min_cgpa = this.filters.min_cgpa;

        const res = await axios.get('http://localhost:5000/api/student/drives', {
          headers: { Authorization: `Bearer ${token}` },
          params
        });
        this.drives = res.data;
      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          this.$router.push('/student/login');
        } else {
          alert('Failed to load drives.');
        }
      } finally {
        this.loading = false;
      }
    },

    clearFilters() {
      this.filters = { search: '', branch: '', year: '', min_cgpa: '' };
      this.fetchDrives();
    },

    truncate(text, length) {
      if (!text) return '';
      return text.length > length ? text.slice(0, length) + '...' : text;
    },

    async applyNow(driveId) {
      if (!confirm('Are you sure you want to apply to this drive?')) return;
      this.applying = driveId;
      try {
        const token = localStorage.getItem('token');
        const res = await axios.post(
          `http://localhost:5000/api/student/drives/${driveId}/apply`,
          {},
          { headers: { Authorization: `Bearer ${token}` } }
        );
        alert(res.data.message);
        // mark as applied in the local list
        const drive = this.drives.find(d => d.id === driveId);
        if (drive) drive.already_applied = true;
      } catch (err) {
        alert(err.response?.data?.error || 'Failed to apply.');
      } finally {
        this.applying = null;
      }
    }
  }
};
</script>
