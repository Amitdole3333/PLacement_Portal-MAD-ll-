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

import StudentLogin from '../views/StudentLogin.vue'
import StudentRegister from '../views/StudentRegister.vue'
import StudentDashboard from '../views/StudentDashboard.vue'
import StudentProfile from '../views/StudentProfile.vue'
import StudentDrives from '../views/StudentDrives.vue'
import StudentDriveDetail from '../views/StudentDriveDetail.vue'
import StudentApplications from '../views/StudentApplications.vue'
import StudentHistory from '../views/StudentHistory.vue'
import StudentExport from '../views/StudentExport.vue'

// Guard for company-only pages
function companyGuard(to, from, next) {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('userRole')
  if (!token || role !== 'company') {
    next('/company/login')
  } else {
    next()
  }
}

// Guard for student-only pages
function studentGuard(to, from, next) {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('userRole')
  if (!token || role !== 'student') {
    next('/student/login')
  } else {
    next()
  }
}

const routes = [
  // Admin routes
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

  // Student public routes
  { path: '/student/login', name: 'StudentLogin', component: StudentLogin },
  { path: '/student/register', name: 'StudentRegister', component: StudentRegister },

  // Student protected routes
  { path: '/student/dashboard', name: 'StudentDashboard', component: StudentDashboard, beforeEnter: studentGuard },
  { path: '/student/profile', name: 'StudentProfile', component: StudentProfile, beforeEnter: studentGuard },
  { path: '/student/drives', name: 'StudentDrives', component: StudentDrives, beforeEnter: studentGuard },
  { path: '/student/drives/:driveId', name: 'StudentDriveDetail', component: StudentDriveDetail, beforeEnter: studentGuard },
  { path: '/student/applications', name: 'StudentApplications', component: StudentApplications, beforeEnter: studentGuard },
  { path: '/student/history', name: 'StudentHistory', component: StudentHistory, beforeEnter: studentGuard },
  { path: '/student/export', name: 'StudentExport', component: StudentExport, beforeEnter: studentGuard },

  // Default redirect
  { path: '/', redirect: '/student/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
