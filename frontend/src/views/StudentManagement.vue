<template>
 <div class="container mt-4">
 <h2>Student Management</h2>
 <div v-if="loading" class="text-center my-5">
 <div class="spinner-border text-primary" role="status">
 <span class="visually-hidden">Loading...</span>
 </div>
 </div>
 <div v-else>
 <table class="table table-striped table-hover mt-3">
 <thead class="table-dark">
 <tr>
 <th>ID</th>
 <th>Name</th>
 <th>Email</th>
 <th>Branch</th>
 <th>CGPA</th>
 <th>Status</th>
 <th>Actions</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="student in students" :key="student.id">
 <td>{{ student.id }}</td>
 <td>{{ student.name }}</td>
 <td>{{ student.email }}</td>
 <td>{{ student.branch }}</td>
 <td>{{ student.cgpa }}</td>
 <td>
 <span class="badge" :class="student.is_blacklisted ? 'bg-danger' : 'bg-success'">
 {{ student.is_blacklisted ? 'Blacklisted' : 'Active' }}
 </span>
 </td>
 <td>
 <div class="d-flex gap-2">
 <!-- Blacklist -->
 <button v-if="!student.is_blacklisted" class="btn btn-sm btn-outline-dark" @click="updateStatus(student.id, 'blacklist')">Blacklist</button>
 <button v-else class="btn btn-sm btn-dark" @click="updateStatus(student.id, 'unblacklist')">Unblacklist</button>
 
 <!-- Delete -->
 <button class="btn btn-sm btn-danger" @click="deleteStudent(student.id)">Delete</button>
 </div>
 </td>
 </tr>
 <tr v-if="students.length === 0">
 <td colspan="7" class="text-center">No students found.</td>
 </tr>
 </tbody>
 </table>
 </div>
 </div>
</template>

<script>
import apiClient from '../api';

export default {
 name: 'StudentManagement',
 data() {
 return {
 students: [],
 loading: true
 };
 },
 mounted() {
 this.fetchStudents();
 },
 methods: {
 async fetchStudents() {
 try {
 const response = await apiClient.get('/admin/students');
 this.students = response.data;
 } catch (error) {
 if (error.response?.status === 401 || error.response?.status === 403) {
 this.$router.push('/admin/login');
 } else {
 alert('Failed to load students.');
 }
 } finally {
 this.loading = false;
 }
 },
 async updateStatus(id, action) {
 try {
 await apiClient.put(`/admin/student/${id}/${action}`, {});
 this.fetchStudents();
 } catch (error) {
 alert(error.response?.data?.error || `Failed to ${action} student.`);
 }
 },
 async deleteStudent(id) {
 if (confirm("Are you sure you want to delete this record?")) {
 try {
 await apiClient.delete(`/admin/student/${id}`);
 this.fetchStudents();
 } catch (error) {
 alert(error.response?.data?.error ||"Failed to delete student.");
 }
 }
 }
 }
};
</script>
