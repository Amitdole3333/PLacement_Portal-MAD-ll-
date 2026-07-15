<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom sticky-top py-3" v-if="!isLandingPage">
      <div class="container">
        <router-link class="navbar-brand d-flex align-items-center fw-bold text-dark" to="/">
          <i class="bi bi-box-fill text-primary me-2"></i>
          Placement Portal
        </router-link>

        <button class="navbar-toggler border-0 shadow-none" type="button" data-bs-toggle="collapse" data-bs-target="#appNav">
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="appNav">
          <!-- Admin nav -->
          <ul class="navbar-nav me-auto" v-if="isAdmin">
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/dashboard">Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/companies">Companies</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/students">Students</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/drives">Drives</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/history">History</router-link></li>
          </ul>

          <!-- Company nav -->
          <ul class="navbar-nav me-auto" v-else-if="isCompany">
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/company/dashboard">Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/company/drives">My Drives</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/company/profile">Profile</router-link></li>
          </ul>

          <!-- Student nav -->
          <ul class="navbar-nav me-auto" v-else-if="isStudent">
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/student/dashboard">Dashboard</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/student/drives">Browse Drives</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/student/applications">My Applications</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/student/profile">Profile</router-link></li>
          </ul>

          <!-- Guest nav (not logged in) -->
          <ul class="navbar-nav me-auto" v-else>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/student/login">Student Login</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/company/login">Company Login</router-link></li>
            <li class="nav-item"><router-link class="nav-link text-dark fw-medium" to="/admin/login">Admin Login</router-link></li>
          </ul>

          <!-- Right side: username + logout -->
          <ul class="navbar-nav ms-auto align-items-center gap-2">
            <li class="nav-item" v-if="isLoggedIn">
              <span class="nav-link text-muted small"><i class="bi bi-person-circle me-1"></i>{{ userName }}</span>
            </li>
            <li class="nav-item" v-if="isLoggedIn">
              <button class="btn btn-outline-dark btn-sm rounded-3 px-3" @click="logout">
                <i class="bi bi-box-arrow-right me-1"></i>Logout
              </button>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <div>
      <router-view></router-view>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      // Reactive auth state kept in sync with localStorage.
      // Plain computed props reading localStorage directly are NOT reactive in Vue 3 Options API.
      authToken: localStorage.getItem('token') || '',
      authRole: localStorage.getItem('userRole') || '',
      authName: localStorage.getItem('userName') || ''
    }
  },
  computed: {
    isLoggedIn() {
      return !!this.authToken
    },
    isAdmin() {
      return this.authRole === 'admin'
    },
    isCompany() {
      return this.authRole === 'company'
    },
    isStudent() {
      return this.authRole === 'student'
    },
    userName() {
      return this.authName
    },
    // Hide the navbar only on the root landing page
    isLandingPage() {
      return this.$route.path === '/'
    }
  },
  watch: {
    // Re-sync reactive state on every route change.
    // This ensures the navbar updates immediately after login redirects here.
    $route() {
      this.syncAuthState()
    }
  },
  methods: {
    syncAuthState() {
      this.authToken = localStorage.getItem('token') || ''
      this.authRole = localStorage.getItem('userRole') || ''
      this.authName = localStorage.getItem('userName') || ''
    },
    logout() {
      // 1. Clear all auth data from localStorage
      localStorage.removeItem('token')
      localStorage.removeItem('userRole')
      localStorage.removeItem('userName')
      // 2. Immediately update reactive data so navbar re-renders without waiting for route change
      this.authToken = ''
      this.authRole = ''
      this.authName = ''
      // 3. Use router.replace (not push) so the browser Back button cannot return to the dashboard
      this.$router.replace('/')
    }
  }
}
</script>

<style>
</style>
