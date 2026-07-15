<template>
 <div class="container mt-4">
 <div class="d-flex justify-content-between align-items-center mb-3">
 <h2>Placement Drives</h2>
 <button class="btn btn-success" @click="openCreateModal">+ Create Drive</button>
 </div>

 <div v-if="message" class="alert" :class="messageType">{{ message }}</div>

 <div v-if="loading" class="text-center my-5">
 <div class="spinner-border text-success" role="status"></div>
 </div>

 <div v-else>
 <table class="table table-striped table-hover">
 <thead class="table-dark">
 <tr>
 <th>#</th>
 <th>Job Title</th>
 <th>Branch</th>
 <th>Min CGPA</th>

 <th>Deadline</th>
 <th>Status</th>
 <th>Apps</th>
 <th>Actions</th>
 </tr>
 </thead>
 <tbody>
 <tr v-for="drive in drives" :key="drive.id">
 <td>{{ drive.id }}</td>
 <td>{{ drive.job_title }}</td>
 <td>{{ drive.eligible_branch }}</td>
 <td>{{ drive.minimum_cgpa }}</td>

 <td>{{ drive.application_deadline }}</td>
 <td>
 <span class="badge" :class="driveStatusClass(drive.status)">{{ drive.status }}</span>
 </td>
 <td>
 <router-link :to="'/company/drives/' + drive.id + '/applicants'" class="btn btn-sm btn-outline-primary">
 {{ drive.application_count }} View
 </router-link>
 </td>
 <td>
 <button class="btn btn-sm btn-warning me-1" @click="openEditModal(drive)"
 :disabled="drive.status === 'closed' || drive.status === 'rejected'">Edit</button>
 <button class="btn btn-sm btn-danger" @click="deleteDrive(drive.id)">Delete</button>
 </td>
 </tr>
 <tr v-if="drives.length === 0">
 <td colspan="8" class="text-center text-muted">No drives found. Create your first placement drive!</td>
 </tr>
 </tbody>
 </table>
 </div>

 <!-- Create / Edit Modal -->
 <div class="modal fade" id="driveModal" tabindex="-1" ref="driveModal">
 <div class="modal-dialog modal-lg">
 <div class="modal-content">
 <div class="modal-header bg-success text-white">
 <h5 class="modal-title">{{ modalMode === 'create' ? 'Create Placement Drive' : 'Edit Placement Drive' }}</h5>
 <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
 </div>
 <div class="modal-body">
 <div v-if="modalError" class="alert alert-danger">{{ modalError }}</div>
 <form @submit.prevent="submitDrive">
 <div class="row mb-3">
 <div class="col-md-6">
 <label class="form-label">Job Title *</label>
 <input type="text" class="form-control" v-model="form.job_title" required />
 </div>
 <div class="col-md-6">
 <label class="form-label">Eligible Branch *</label>
 <select class="form-select" v-model="form.eligible_branch" required>
 <option value="">Select Branch</option>
 <option>Computer Science</option>
 <option>Information Technology</option>
 <option>Electronics</option>
 <option>Mechanical</option>
 <option>Civil</option>
 <option>Electrical</option>
 <option>Chemical</option>
 </select>
 </div>
 </div>
 <div class="row mb-3">
 <div class="col-md-6">
 <label class="form-label">Minimum CGPA</label>
 <input type="number" class="form-control" v-model="form.minimum_cgpa" min="0" max="10" step="0.1" />
 </div>
 <div class="col-md-6">
 <label class="form-label">Application Deadline *</label>
 <input type="date" class="form-control" v-model="form.application_deadline" :min="today" required />
 </div>
 </div>
 <div class="mb-3">
 <label class="form-label">Job Description *</label>
 <textarea class="form-control" rows="4" v-model="form.job_description" required></textarea>
 </div>
 <div class="modal-footer px-0 pb-0">
 <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
 <button type="submit" class="btn btn-success" :disabled="submitting">
 <span v-if="submitting" class="spinner-border spinner-border-sm me-1"></span>
 {{ modalMode === 'create' ? 'Create Drive' : 'Save Changes' }}
 </button>
 </div>
 </form>
 </div>
 </div>
 </div>
 </div>
 </div>
</template>

<script>
import apiClient from '../api';
import { Modal } from 'bootstrap';

export default {
 name: 'CompanyDrives',
 data() {
 return {
 drives: [],
 loading: true,
 message: '',
 messageType: 'alert-success',
 modalMode: 'create',
 editingDriveId: null,
 form: {
 job_title: '',
 job_description: '',
 eligible_branch: '',
 minimum_cgpa: 0,
 application_deadline: ''
 },
 modalError: '',
 submitting: false,
 bsModal: null
 };
 },
 computed: {
 today() {
 return new Date().toISOString().split('T')[0];
 }
 },
 mounted() {
 this.fetchDrives();
 // initialise bootstrap modal instance
 this.bsModal = new Modal(this.$refs.driveModal);
 },
 methods: {
 async fetchDrives() {
 this.loading = true;
 try {
 const response = await apiClient.get('/company/drives');
 this.drives = response.data;
 } catch (error) {
 if (error.response?.status !== 401 && error.response?.status !== 422) {
 this.showMessage('Failed to load drives. Please refresh the page.', 'alert-danger');
 }
 } finally {
 this.loading = false;
 }
 },
 openCreateModal() {
 this.modalMode = 'create';
 this.editingDriveId = null;
 this.form = { job_title: '', job_description: '', eligible_branch: '', minimum_cgpa: 0, application_deadline: '' };
 this.modalError = '';
 this.bsModal.show();
 },
 openEditModal(drive) {
 this.modalMode = 'edit';
 this.editingDriveId = drive.id;
 this.form = {
 job_title: drive.job_title,
 job_description: '', // fetch full details
 eligible_branch: drive.eligible_branch,
 minimum_cgpa: drive.minimum_cgpa,
 application_deadline: drive.application_deadline
 };
 this.modalError = '';
 // load full description from server
 this.loadDriveDetails(drive.id);
 this.bsModal.show();
 },
 async loadDriveDetails(id) {
 try {
 const response = await apiClient.get(`/company/drives/${id}`);
 this.form.job_description = response.data.job_description;

 } catch (e) {
 // silent - user can retype description
 }
 },
 async submitDrive() {
 this.submitting = true;
 this.modalError = '';
 const payload = {
 job_title: this.form.job_title,
 job_description: this.form.job_description,
 eligible_branch: this.form.eligible_branch,
 minimum_cgpa: this.form.minimum_cgpa,
 application_deadline: this.form.application_deadline
 };
 try {
 if (this.modalMode === 'create') {
 await apiClient.post('/company/drives', payload);
 this.showMessage('Drive created successfully. Pending admin approval.', 'alert-success');
 } else {
 await apiClient.put(`/company/drives/${this.editingDriveId}`, payload);
 this.showMessage('Drive updated successfully.', 'alert-success');
 }
 this.bsModal.hide();
 this.fetchDrives();
 } catch (error) {
 const status = error.response?.status;
 if (status === 403) {
 this.modalError = error.response.data?.error || 'Your company account is not approved yet. Please wait for admin approval.';
 } else if (status === 400) {
 this.modalError = error.response.data?.error || 'Please fill all required fields correctly.';
 } else {
 this.modalError = error.response?.data?.error || 'An unexpected error occurred. Please try again.';
 }
 } finally {
 this.submitting = false;
 }
 },
    async deleteDrive(id) {
      if (!confirm('Are you sure you want to delete this drive? All dependent applications will also be deleted.')) return;
      try {
        await apiClient.delete(`/company/drives/${id}`);
        this.showMessage('Drive deleted successfully.', 'alert-success');
        this.fetchDrives();
      } catch (error) {
        this.showMessage(error.response?.data?.error || 'Failed to delete drive. Please try again.', 'alert-danger');
      }
    },
 driveStatusClass(status) {
 if (status === 'open') return 'bg-success';
 if (status === 'pending') return 'bg-warning text-dark';
 if (status === 'closed') return 'bg-secondary';
 if (status === 'rejected') return 'bg-danger';
 return 'bg-secondary';
 },
 showMessage(msg, type) {
 this.message = msg;
 this.messageType = type;
 setTimeout(() => { this.message = ''; }, 4000);
 }
 }
};
</script>
