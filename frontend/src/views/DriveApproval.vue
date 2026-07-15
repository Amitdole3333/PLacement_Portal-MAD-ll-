<template>
 <div class="container mt-4">
 <h2>Placement Drive Approval</h2>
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
 <th>Company Name</th>
 <th>Job Title</th>
 <th>Status</th>
 <th>Actions</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="drive in drives" :key="drive.id">
 <td>{{ drive.id }}</td>
 <td>{{ drive.company_name }}</td>
 <td>{{ drive.job_title }}</td>
 <td>
 <span class="badge" :class="getStatusClass(drive.status)">
 {{ drive.status }}
 </span>
 </td>
 <td>
 <button v-if="drive.status === 'pending'" class="btn btn-sm btn-success me-2" @click="updateStatus(drive.id, 'approve')">Approve</button>
 <button v-if="drive.status === 'pending'" class="btn btn-sm btn-danger me-2" @click="updateStatus(drive.id, 'reject')">Reject</button>
 <button v-if="drive.status === 'open'" class="btn btn-sm btn-warning me-2" @click="updateStatus(drive.id, 'close')">Close</button>
 <button class="btn btn-sm btn-danger" @click="deleteDrive(drive.id)">Delete</button>
 </td>
 </tr>
 <tr v-if="drives.length === 0">
 <td colspan="5" class="text-center">No placement drives found.</td>
 </tr>
 </tbody>
 </table>
 </div>
 </div>
</template>

<script>
import apiClient from '../api';

export default {
 name: 'DriveApproval',
 data() {
 return {
 drives: [],
 loading: true
 };
 },
 mounted() {
 this.fetchDrives();
 },
 methods: {
 async fetchDrives() {
 try {
 const response = await apiClient.get('/admin/drives');
 this.drives = response.data;
 } catch (error) {
 if (error.response?.status === 401 || error.response?.status === 403) {
 this.$router.push('/admin/login');
 } else {
 alert('Failed to load drives.');
 }
 } finally {
 this.loading = false;
 }
 },
 async updateStatus(id, action) {
 try {
 await apiClient.put(`/admin/drive/${id}/${action}`, {});
 this.fetchDrives();
 } catch (error) {
 alert(error.response?.data?.error || `Failed to ${action} drive.`);
 }
 },
 async deleteDrive(id) {
 if (!confirm('Are you sure you want to delete this drive? All dependent applications will also be deleted.')) return;
 try {
 await apiClient.delete(`/admin/drive/${id}`);
 this.fetchDrives();
 } catch (error) {
 alert(error.response?.data?.error || 'Failed to delete drive.');
 }
 },
 getStatusClass(status) {
 if (status === 'open') return 'bg-success';
 if (status === 'pending') return 'bg-warning text-dark';
 if (status === 'rejected') return 'bg-danger';
 if (status === 'closed') return 'bg-secondary';
 return 'bg-dark';
 }
 }
};
</script>
