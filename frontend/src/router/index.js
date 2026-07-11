import { createRouter, createWebHistory } from 'vue-router'

import AdminLogin from '../views/AdminLogin.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import CompanyApproval from '../views/CompanyApproval.vue'
import StudentManagement from '../views/StudentManagement.vue'
import DriveApproval from '../views/DriveApproval.vue'

import CompanyLogin from '../views/CompanyLogin.vue'
import CompanyRegister from '../views/CompanyRegister.vue'
import CompanyDashboard from '../views/CompanyDashboard.vue'
import CompanyProfile from '../views/CompanyProfile.vue'
import CompanyDrives from '../views/CompanyDrives.vue'
import CompanyApplicants from '../views/CompanyApplicants.vue'

// guard for company-only pages
function companyGuard(to, from, next) {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('userRole')
  if (!token || role !== 'company') {
    next('/company/login')
  } else {
    next()
  }
}

const routes = [
  // Admin routes (unchanged)
  { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
  { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard },
  { path: '/admin/companies', name: 'CompanyApproval', component: CompanyApproval },
  { path: '/admin/students', name: 'StudentManagement', component: StudentManagement },
  { path: '/admin/drives', name: 'DriveApproval', component: DriveApproval },

  // Company public routes
  { path: '/company/login', name: 'CompanyLogin', component: CompanyLogin },
  { path: '/company/register', name: 'CompanyRegister', component: CompanyRegister },

  // Company protected routes
  { path: '/company/dashboard', name: 'CompanyDashboard', component: CompanyDashboard, beforeEnter: companyGuard },
  { path: '/company/profile', name: 'CompanyProfile', component: CompanyProfile, beforeEnter: companyGuard },
  { path: '/company/drives', name: 'CompanyDrives', component: CompanyDrives, beforeEnter: companyGuard },
  { path: '/company/drives/:driveId/applicants', name: 'CompanyApplicants', component: CompanyApplicants, beforeEnter: companyGuard },

  // default redirect
  { path: '/', redirect: '/company/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
