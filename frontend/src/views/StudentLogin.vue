<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-5">
        <div class="card shadow">
          <div class="card-body p-4">
            <h3 class="card-title mb-4 text-center">Student Login</h3>

            <div v-if="error" class="alert alert-danger">{{ error }}</div>

            <form @submit.prevent="login">
              <div class="mb-3">
                <label for="email" class="form-label">Email</label>
                <input
                  id="email"
                  v-model="form.email"
                  type="email"
                  class="form-control"
                  placeholder="you@example.com"
                  required
                />
              </div>
              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input
                  id="password"
                  v-model="form.password"
                  type="password"
                  class="form-control"
                  placeholder="Your password"
                  required
                />
              </div>
              <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
                Login
              </button>
            </form>

            <hr />
            <p class="text-center mb-0">
              Don't have an account?
              <router-link to="/student/register">Register here</router-link>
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
  name: 'StudentLogin',
  data() {
    return {
      form: {
        email: '',
        password: ''
      },
      error: '',
      loading: false
    };
  },
  methods: {
    async login() {
      this.error = '';
      this.loading = true;
      try {
        const response = await axios.post('http://localhost:5000/api/auth/login', this.form);
        const { access_token, user } = response.data;

        if (user.role !== 'student') {
          this.error = 'This login is for students only.';
          return;
        }

        localStorage.setItem('token', access_token);
        localStorage.setItem('userRole', user.role);
        localStorage.setItem('userName', user.name);
        this.$router.push('/student/dashboard');
      } catch (err) {
        this.error = err.response?.data?.error || 'Login failed. Please try again.';
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
