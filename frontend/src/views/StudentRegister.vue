<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        <div class="card shadow">
          <div class="card-body p-4">
            <h3 class="card-title mb-4 text-center">Student Registration</h3>

            <div v-if="error" class="alert alert-danger">{{ error }}</div>
            <div v-if="success" class="alert alert-success">{{ success }}</div>

            <form @submit.prevent="register">
              <div class="mb-3">
                <label for="name" class="form-label">Full Name</label>
                <input
                  id="name"
                  v-model="form.name"
                  type="text"
                  class="form-control"
                  placeholder="Your full name"
                  required
                />
              </div>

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
                  placeholder="Minimum 6 characters"
                  required
                />
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="branch" class="form-label">Branch</label>
                  <select id="branch" v-model="form.branch" class="form-select" required>
                    <option value="">-- Select Branch --</option>
                    <option>Computer Science</option>
                    <option>Information Technology</option>
                    <option>Electronics</option>
                    <option>Mechanical</option>
                    <option>Civil</option>
                    <option>Electrical</option>
                    <option>Chemical</option>
                  </select>
                </div>

                <div class="col-md-6 mb-3">
                  <label for="year" class="form-label">Graduation Year</label>
                  <input
                    id="year"
                    v-model.number="form.year"
                    type="number"
                    class="form-control"
                    placeholder="e.g. 2025"
                    min="2020"
                    max="2030"
                    required
                  />
                </div>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="cgpa" class="form-label">CGPA</label>
                  <input
                    id="cgpa"
                    v-model.number="form.cgpa"
                    type="number"
                    step="0.01"
                    min="0"
                    max="10"
                    class="form-control"
                    placeholder="e.g. 8.5"
                    required
                  />
                </div>

                <div class="col-md-6 mb-3">
                  <label for="phone" class="form-label">Phone <span class="text-muted">(optional)</span></label>
                  <input
                    id="phone"
                    v-model="form.phone"
                    type="text"
                    class="form-control"
                    placeholder="10-digit number"
                  />
                </div>
              </div>

              <button type="submit" class="btn btn-success w-100" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
                Register
              </button>
            </form>

            <hr />
            <p class="text-center mb-0">
              Already registered?
              <router-link to="/student/login">Login here</router-link>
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
  name: 'StudentRegister',
  data() {
    return {
      form: {
        name: '',
        email: '',
        password: '',
        branch: '',
        year: '',
        cgpa: '',
        phone: ''
      },
      error: '',
      success: '',
      loading: false
    };
  },
  methods: {
    async register() {
      this.error = '';
      this.success = '';

      if (this.form.password.length < 6) {
        this.error = 'Password must be at least 6 characters.';
        return;
      }
      if (this.form.cgpa < 0 || this.form.cgpa > 10) {
        this.error = 'CGPA must be between 0 and 10.';
        return;
      }

      this.loading = true;
      try {
        await axios.post('http://localhost:5000/api/auth/register/student', this.form);
        this.success = 'Registration successful! You can now login.';
        // clear form
        this.form = { name: '', email: '', password: '', branch: '', year: '', cgpa: '', phone: '' };
        setTimeout(() => {
          this.$router.push('/student/login');
        }, 1500);
      } catch (err) {
        this.error = err.response?.data?.error || 'Registration failed. Please try again.';
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
