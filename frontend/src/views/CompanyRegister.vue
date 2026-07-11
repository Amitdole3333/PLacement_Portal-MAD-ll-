<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        <div class="card shadow-sm">
          <div class="card-header bg-success text-white text-center">
            <h4>Company Registration</h4>
          </div>
          <div class="card-body">
            <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>
            <div v-if="successMessage" class="alert alert-success">{{ successMessage }}</div>
            <form @submit.prevent="handleRegister">
              <div class="mb-3">
                <label class="form-label">Company Name *</label>
                <input type="text" class="form-control" v-model="form.company_name" required />
              </div>
              <div class="mb-3">
                <label class="form-label">HR Name *</label>
                <input type="text" class="form-control" v-model="form.hr_name" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Email *</label>
                <input type="email" class="form-control" v-model="form.email" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Password *</label>
                <input type="password" class="form-control" v-model="form.password" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Website</label>
                <input type="url" class="form-control" v-model="form.website" placeholder="https://yourcompany.com" />
              </div>
              <button type="submit" class="btn btn-success w-100" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                Register
              </button>
            </form>
            <hr />
            <p class="text-center mb-0">
              Already have an account?
              <router-link to="/company/login">Login here</router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'CompanyRegister',
  data() {
    return {
      form: {
        company_name: '',
        hr_name: '',
        email: '',
        password: '',
        website: ''
      },
      errorMessage: '',
      successMessage: '',
      loading: false
    };
  },
  methods: {
    async handleRegister() {
      this.loading = true;
      this.errorMessage = '';
      this.successMessage = '';
      try {
        await axios.post('http://localhost:5000/api/auth/register/company', this.form);
        this.successMessage = 'Registration successful! Please wait for admin approval before logging in.';
        this.form = { company_name: '', hr_name: '', email: '', password: '', website: '' };
      } catch (error) {
        this.errorMessage = error.response?.data?.error || 'Registration failed.';
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
