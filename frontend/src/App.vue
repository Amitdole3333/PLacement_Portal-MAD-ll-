<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
      <div class="container">
        <a class="navbar-brand" href="#">Placement Portal</a>
        <div class="collapse navbar-collapse" id="navbarNav">

          <!-- Admin nav links -->
          <ul class="navbar-nav me-auto" v-if="isAdmin">
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/companies">Companies</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/students">Students</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/drives">Drives</router-link>
            </li>
          </ul>

          <!-- Company nav links -->
          <ul class="navbar-nav me-auto" v-if="isCompany">
            <li class="nav-item">
              <router-link class="nav-link" to="/company/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/company/profile">Profile</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/company/drives">My Drives</router-link>
            </li>
          </ul>

          <!-- Student nav links -->
          <ul class="navbar-nav me-auto" v-if="isStudent">
            <li class="nav-item">
              <router-link class="nav-link" to="/student/dashboard">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/drives">Drives</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/applications">My Applications</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/history">History</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/profile">Profile</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/student/export">Export CSV</router-link>
            </li>
          </ul>

          <ul class="navbar-nav ms-auto">
            <li class="nav-item" v-if="isLoggedIn">
              <span class="nav-link text-light">{{ userName }}</span>
            </li>
            <li class="nav-item" v-if="isLoggedIn">
              <button class="btn btn-link nav-link" @click="logout">Logout</button>
            </li>
            <li class="nav-item" v-if="!isLoggedIn">
              <router-link class="nav-link" to="/admin/login">Admin Login</router-link>
            </li>
            <li class="nav-item" v-if="!isLoggedIn">
              <router-link class="nav-link" to="/company/login">Company Login</router-link>
            </li>
            <li class="nav-item" v-if="!isLoggedIn">
              <router-link class="nav-link" to="/student/login">Student Login</router-link>
            </li>
          </ul>
        </div>
      </div>
    </nav>
    <div class="container mt-4">
      <router-view></router-view>
    </div>
  </div>
</template>

<script>
export default {
  computed: {
    isLoggedIn() {
      return !!localStorage.getItem('token');
    },
    isAdmin() {
      return localStorage.getItem('userRole') === 'admin';
    },
    isCompany() {
      return localStorage.getItem('userRole') === 'company';
    },
    isStudent() {
      return localStorage.getItem('userRole') === 'student';
    },
    userName() {
      return localStorage.getItem('userName') || '';
    }
  },
  methods: {
    logout() {
      const role = localStorage.getItem('userRole');
      localStorage.removeItem('token');
      localStorage.removeItem('userRole');
      localStorage.removeItem('userName');
      if (role === 'company') {
        this.$router.push('/company/login');
      } else if (role === 'student') {
        this.$router.push('/student/login');
      } else {
        this.$router.push('/admin/login');
      }
    }
  }
}
</script>

<style>
</style>
