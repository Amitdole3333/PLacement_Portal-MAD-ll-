<template>
 <div class="landing-page bg-white">
 <!-- NAVBAR -->
 <nav class="navbar navbar-expand-lg sticky-top bg-white border-bottom shadow-sm py-3">
 <div class="container">
 <a class="navbar-brand d-flex align-items-center fw-bold text-primary" href="#">
 <i class="bi bi-building me-2"></i>
 University Placement Portal
 </a>
 <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#landingNav">
 <span class="navbar-toggler-icon"></span>
 </button>
 <div class="collapse navbar-collapse" id="landingNav">
 <ul class="navbar-nav ms-auto align-items-center gap-3">
 <li class="nav-item">
 <router-link to="/student/login" class="nav-link text-dark fw-medium">Student Portal</router-link>
 </li>
 <li class="nav-item">
 <router-link to="/company/login" class="nav-link text-dark fw-medium">Company Portal</router-link>
 </li>
 <li class="nav-item">
 <router-link to="/admin/login" class="btn btn-outline-primary fw-medium px-4">Admin Login</router-link>
 </li>
 </ul>
 </div>
 </div>
 </nav>

 <!-- HERO SECTION -->
 <section class="py-5 py-lg-6 bg-white border-bottom">
 <div class="container py-5">
 <div class="row align-items-center">
 <div class="col-lg-8 mx-auto text-center">
 <h1 class="display-4 fw-bold text-dark mb-4">
 Enterprise Campus Placement System
 </h1>
 <p class="fs-5 text-muted mb-5">
 A centralized platform designed to streamline campus recruitment, manage student applications, and facilitate seamless interactions between the university and corporate partners.
 </p>
 <div class="d-flex justify-content-center gap-3">
 <router-link to="/student/login" class="btn btn-primary btn-lg px-5">
 Student Access
 </router-link>
 <router-link to="/company/login" class="btn btn-secondary btn-lg px-5">
 Corporate Access
 </router-link>
 </div>
 </div>
 </div>
 </div>
 </section>

 <!-- FEATURES SECTION -->
 <section class="py-5 bg-white">
 <div class="container py-5">
 <div class="text-center mb-5">
 <h2 class="fw-bold text-dark">System Modules</h2>
 <hr class="w-25 mx-auto text-primary" style="height: 3px; opacity: 1;">
 </div>
 
 <div class="row g-4 mt-4">
 <!-- Placement Cell -->
 <div class="col-md-4">
 <div class="card h-100 border shadow-sm">
 <div class="card-body p-4 text-center">
 <i class="bi bi-shield-lock fs-1 text-primary mb-3"></i>
 <h4 class="fw-bold text-dark">Administration</h4>
 <p class="text-muted mb-0 mt-3">
 Comprehensive oversight of the recruitment process. Verify corporate registrations, approve placement drives, and generate detailed analytical reports.
 </p>
 </div>
 </div>
 </div>
 
 <!-- Companies -->
 <div class="col-md-4">
 <div class="card h-100 border shadow-sm">
 <div class="card-body p-4 text-center">
 <i class="bi bi-buildings fs-1 text-primary mb-3"></i>
 <h4 class="fw-bold text-dark">Corporate Partners</h4>
 <p class="text-muted mb-0 mt-3">
 Direct access to the student talent pool. Publish job opportunities, review digital resumes, and update applicant statuses in real time.
 </p>
 </div>
 </div>
 </div>
 
 <!-- Students -->
 <div class="col-md-4">
 <div class="card h-100 border shadow-sm">
 <div class="card-body p-4 text-center">
 <i class="bi bi-mortarboard fs-1 text-primary mb-3"></i>
 <h4 class="fw-bold text-dark">Students</h4>
 <p class="text-muted mb-0 mt-3">
 Unified academic profiles. Submit one-click applications to approved placement drives and monitor recruitment progression.
 </p>
 </div>
 </div>
 </div>
 </div>
 </div>
 </section>

 <!-- FOOTER -->
 <footer class="bg-dark text-white py-4">
 <div class="container text-center py-3">
 <p class="mb-0">&copy; 2026 University Placement Portal. All rights reserved.</p>
 <div class="mt-2 text-muted small">
 An Enterprise Resource Planning (ERP) Module
 </div>
 </div>
 </footer>
 </div>
</template>

<script>
export default {
 name: 'LandingPage'
}
</script>

<style scoped>
</style>
