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
              <span class="badge" :class="student.is_active ? 'bg-success' : 'bg-danger'">
                {{ student.is_active ? 'Active' : 'Inactive' }}
              </span>
            </td>
            <td>
              <button v-if="student.is_active" class="btn btn-sm btn-danger" @click="updateStatus(student.id, 'deactivate')">Deactivate</button>
              <button v-else class="btn btn-sm btn-success" @click="updateStatus(student.id, 'activate')">Activate</button>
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
import axios from 'axios';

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
        const token = localStorage.getItem('token');
        const response = await axios.get('http://localhost:5000/api/admin/students', {
          headers: { Authorization: `Bearer ${token}` }
        });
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
        const token = localStorage.getItem('token');
        await axios.put(`http://localhost:5000/api/admin/student/${id}/${action}`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.fetchStudents();
      } catch (error) {
        alert(error.response?.data?.error || `Failed to ${action} student.`);
      }
    }
  }
};
</script>
