<template>
  <div class="container mt-4">
    <h2>Company Profile</h2>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-success" role="status"></div>
    </div>

    <div v-else>
      <div class="card shadow-sm mb-4">
        <div class="card-header d-flex justify-content-between align-items-center">
          <span>Profile Details</span>
          <span class="badge" :class="statusBadgeClass">{{ profile.approval_status }}</span>
        </div>
        <div class="card-body">
          <div v-if="successMessage" class="alert alert-success">{{ successMessage }}</div>
          <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>

          <form @submit.prevent="updateProfile">
            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label">Company Name *</label>
                <input type="text" class="form-control" v-model="profile.company_name" required />
              </div>
              <div class="col-md-6">
                <label class="form-label">Website</label>
                <input type="url" class="form-control" v-model="profile.website" placeholder="https://example.com" />
              </div>
            </div>

            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label">HR Name *</label>
                <input type="text" class="form-control" v-model="profile.hr_name" required />
              </div>
              <div class="col-md-6">
                <label class="form-label">HR Email *</label>
                <input type="email" class="form-control" v-model="profile.hr_email" required />
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label">Company Description</label>
              <textarea class="form-control" rows="4" v-model="profile.description" placeholder="Tell students about your company..."></textarea>
            </div>

            <div class="mb-3">
              <label class="form-label text-muted">Approval Status (read-only)</label>
              <input type="text" class="form-control" :value="profile.approval_status" disabled />
            </div>

            <button type="submit" class="btn btn-success" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
              Save Changes
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'CompanyProfile',
  data() {
    return {
      profile: {},
      loading: true,
      saving: false,
      successMessage: '',
      errorMessage: ''
    };
  },
  computed: {
    statusBadgeClass() {
      if (this.profile.approval_status === 'approved') return 'bg-success';
      if (this.profile.approval_status === 'pending') return 'bg-warning text-dark';
      if (this.profile.approval_status === 'rejected') return 'bg-danger';
      if (this.profile.approval_status === 'blacklisted') return 'bg-dark';
      return 'bg-secondary';
    }
  },
  mounted() {
    this.fetchProfile();
  },
  methods: {
    async fetchProfile() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/company/profile', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.profile = response.data;
      } catch (error) {
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/company/login');
        } else {
          this.errorMessage = 'Failed to load profile.';
        }
      } finally {
        this.loading = false;
      }
    },
    async updateProfile() {
      this.saving = true;
      this.successMessage = '';
      this.errorMessage = '';
      try {
        const token = localStorage.getItem('token');
        // only send editable fields, never approval_status
        const payload = {
          company_name: this.profile.company_name,
          hr_name: this.profile.hr_name,
          hr_email: this.profile.hr_email,
          website: this.profile.website || '',
          description: this.profile.description || ''
        };
        await axios.put('http://localhost:5000/api/company/profile', payload, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.successMessage = 'Profile updated successfully!';
      } catch (error) {
        this.errorMessage = error.response?.data?.error || 'Failed to update profile.';
      } finally {
        this.saving = false;
      }
    }
  }
};
</script>
