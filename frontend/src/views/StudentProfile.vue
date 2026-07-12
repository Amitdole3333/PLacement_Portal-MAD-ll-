<template>
  <div class="container mt-4">
    <h2>My Profile</h2>

    <div v-if="pageLoading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else class="row">
      <!-- Edit Profile Form -->
      <div class="col-md-7 mb-4">
        <div class="card">
          <div class="card-header"><strong>Edit Profile</strong></div>
          <div class="card-body">
            <div v-if="profileError" class="alert alert-danger">{{ profileError }}</div>
            <div v-if="profileSuccess" class="alert alert-success">{{ profileSuccess }}</div>

            <form @submit.prevent="updateProfile">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input v-model="form.name" type="text" class="form-control" required />
              </div>

              <div class="mb-3">
                <label class="form-label">Email</label>
                <input :value="profile.email" type="email" class="form-control" disabled />
                <small class="text-muted">Email cannot be changed.</small>
              </div>

              <div class="mb-3">
                <label class="form-label">Phone</label>
                <input
                  v-model="form.phone"
                  type="text"
                  class="form-control"
                  placeholder="10-digit number"
                />
              </div>

              <div class="mb-3">
                <label class="form-label">Branch</label>
                <select v-model="form.branch" class="form-select" required>
                  <option>Computer Science</option>
                  <option>Information Technology</option>
                  <option>Electronics</option>
                  <option>Mechanical</option>
                  <option>Civil</option>
                  <option>Electrical</option>
                  <option>Chemical</option>
                </select>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">CGPA</label>
                  <input
                    v-model.number="form.cgpa"
                    type="number"
                    step="0.01"
                    min="0"
                    max="10"
                    class="form-control"
                    required
                  />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Graduation Year</label>
                  <input
                    v-model.number="form.year"
                    type="number"
                    min="2020"
                    max="2030"
                    class="form-control"
                    required
                  />
                </div>
              </div>

              <button type="submit" class="btn btn-primary" :disabled="savingProfile">
                <span v-if="savingProfile" class="spinner-border spinner-border-sm me-2" role="status"></span>
                Save Changes
              </button>
            </form>
          </div>
        </div>
      </div>

      <!-- Resume Upload -->
      <div class="col-md-5 mb-4">
        <div class="card">
          <div class="card-header"><strong>Resume</strong></div>
          <div class="card-body">
            <div v-if="resumeError" class="alert alert-danger">{{ resumeError }}</div>
            <div v-if="resumeSuccess" class="alert alert-success">{{ resumeSuccess }}</div>

            <div class="mb-3">
              <p v-if="profile.resume">
                Current file:
                <span class="badge bg-secondary">{{ profile.resume }}</span>
              </p>
              <p v-else class="text-muted">No resume uploaded yet.</p>
            </div>

            <div class="mb-3">
              <label class="form-label">Upload Resume <span class="text-muted">(PDF, DOC, DOCX — max 5MB)</span></label>
              <input
                type="file"
                class="form-control"
                accept=".pdf,.doc,.docx"
                @change="onFileChange"
                ref="resumeInput"
              />
            </div>

            <button
              class="btn btn-success"
              @click="uploadResume"
              :disabled="!selectedFile || uploadingResume"
            >
              <span v-if="uploadingResume" class="spinner-border spinner-border-sm me-2" role="status"></span>
              {{ profile.resume ? 'Replace Resume' : 'Upload Resume' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'StudentProfile',
  data() {
    return {
      profile: {},
      form: {
        name: '',
        phone: '',
        branch: '',
        cgpa: '',
        year: ''
      },
      selectedFile: null,
      pageLoading: true,
      savingProfile: false,
      uploadingResume: false,
      profileError: '',
      profileSuccess: '',
      resumeError: '',
      resumeSuccess: ''
    };
  },
  mounted() {
    this.fetchProfile();
  },
  methods: {
    async fetchProfile() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('http://localhost:5000/api/student/profile', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.profile = res.data;
        this.form.name = res.data.name;
        this.form.phone = res.data.phone || '';
        this.form.branch = res.data.branch;
        this.form.cgpa = res.data.cgpa;
        this.form.year = res.data.year;
      } catch (err) {
        if (err.response?.status === 401 || err.response?.status === 403) {
          this.$router.push('/student/login');
        }
      } finally {
        this.pageLoading = false;
      }
    },

    async updateProfile() {
      this.profileError = '';
      this.profileSuccess = '';

      if (this.form.phone && (!/^\d+$/.test(this.form.phone) || this.form.phone.length < 10)) {
        this.profileError = 'Phone must be at least 10 digits.';
        return;
      }

      this.savingProfile = true;
      try {
        const token = localStorage.getItem('token');
        await axios.put('http://localhost:5000/api/student/profile', this.form, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.profileSuccess = 'Profile updated successfully!';
        // refresh profile data
        await this.fetchProfile();
        // update name in localStorage
        localStorage.setItem('userName', this.form.name);
      } catch (err) {
        this.profileError = err.response?.data?.error || 'Failed to update profile.';
      } finally {
        this.savingProfile = false;
      }
    },

    onFileChange(event) {
      this.selectedFile = event.target.files[0] || null;
    },

    async uploadResume() {
      this.resumeError = '';
      this.resumeSuccess = '';

      if (!this.selectedFile) return;

      const formData = new FormData();
      formData.append('resume', this.selectedFile);

      this.uploadingResume = true;
      try {
        const token = localStorage.getItem('token');
        const res = await axios.post('http://localhost:5000/api/student/resume', formData, {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'multipart/form-data'
          }
        });
        this.resumeSuccess = res.data.message;
        this.profile.resume = res.data.filename;
        this.selectedFile = null;
        this.$refs.resumeInput.value = '';
      } catch (err) {
        this.resumeError = err.response?.data?.error || 'Upload failed. Please try again.';
      } finally {
        this.uploadingResume = false;
      }
    }
  }
};
</script>
