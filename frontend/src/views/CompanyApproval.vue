<template>
  <div class="container mt-4">
    <h2>Company Approval</h2>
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
            <th>HR Email</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="company in companies" :key="company.id">
            <td>{{ company.id }}</td>
            <td>{{ company.company_name }}</td>
            <td>{{ company.hr_email }}</td>
            <td>
              <span class="badge" :class="getStatusClass(company.approval_status)">
                {{ company.approval_status }}
              </span>
            </td>
            <td>
              <button v-if="company.approval_status === 'pending'" class="btn btn-sm btn-success me-2" @click="updateStatus(company.id, 'approve')">Approve</button>
              <button v-if="company.approval_status === 'pending'" class="btn btn-sm btn-danger me-2" @click="updateStatus(company.id, 'reject')">Reject</button>
              <button v-if="!company.is_blacklisted" class="btn btn-sm btn-dark me-2" @click="updateStatus(company.id, 'blacklist')">Blacklist</button>
              <button v-if="company.is_blacklisted" class="btn btn-sm btn-warning" @click="updateStatus(company.id, 'activate')">Activate</button>
            </td>
          </tr>
          <tr v-if="companies.length === 0">
            <td colspan="5" class="text-center">No companies found.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'CompanyApproval',
  data() {
    return {
      companies: [],
      loading: true
    };
  },
  mounted() {
    this.fetchCompanies();
  },
  methods: {
    async fetchCompanies() {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/admin/companies', {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.companies = response.data;
      } catch (error) {
        if (error.response?.status === 401 || error.response?.status === 403) {
          this.$router.push('/admin/login');
        } else {
          alert('Failed to load companies.');
        }
      } finally {
        this.loading = false;
      }
    },
    async updateStatus(id, action) {
      try {
        const token = localStorage.getItem('token');
        await axios.put(`http://localhost:5000/api/admin/company/${id}/${action}`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.fetchCompanies();
      } catch (error) {
        alert(error.response?.data?.error || `Failed to ${action} company.`);
      }
    },
    getStatusClass(status) {
      if (status === 'approved') return 'bg-success';
      if (status === 'pending') return 'bg-warning text-dark';
      if (status === 'rejected') return 'bg-danger';
      if (status === 'blacklisted') return 'bg-dark';
      return 'bg-secondary';
    }
  }
};
</script>
