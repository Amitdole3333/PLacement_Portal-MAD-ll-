import { createRouter, createWebHistory } from 'vue-router'

import AdminLogin from '../views/AdminLogin.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import CompanyApproval from '../views/CompanyApproval.vue'
import StudentManagement from '../views/StudentManagement.vue'
import DriveApproval from '../views/DriveApproval.vue'

const routes = [
  { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
  { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard },
  { path: '/admin/companies', name: 'CompanyApproval', component: CompanyApproval },
  { path: '/admin/students', name: 'StudentManagement', component: StudentManagement },
  { path: '/admin/drives', name: 'DriveApproval', component: DriveApproval }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
