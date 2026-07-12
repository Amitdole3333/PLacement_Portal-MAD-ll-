<template>
  <div class="container mt-4">
    <h2>Export Placement History</h2>
    <p class="text-muted">Generate and download a CSV file of all your placement applications.</p>

    <div class="card mt-3">
      <div class="card-body">
        <div v-if="message" :class="`alert alert-${messageType}`">{{ message }}</div>

        <p>The CSV will include:</p>
        <ul>
          <li>Student ID and Name</li>
          <li>Company Name</li>
          <li>Job Title</li>
          <li>Date Applied</li>
          <li>Current Status</li>
        </ul>

        <div class="d-flex gap-3 mt-3">
          <button
            class="btn btn-primary"
            @click="triggerExport"
            :disabled="exporting"
          >
            <span v-if="exporting" class="spinner-border spinner-border-sm me-2" role="status"></span>
            {{ exporting ? 'Generating...' : 'Generate CSV Export' }}
          </button>

          <button
            class="btn btn-success"
            @click="downloadExport"
            :disabled="downloading"
          >
            <span v-if="downloading" class="spinner-border spinner-border-sm me-2" role="status"></span>
            {{ downloading ? 'Downloading...' : 'Download Latest Export' }}
          </button>
        </div>

        <p class="text-muted small mt-3">
          Note: Click "Generate CSV Export" first, wait a few seconds, then click "Download Latest Export".
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'StudentExport',
  data() {
    return {
      exporting: false,
      downloading: false,
      message: '',
      messageType: 'info'
    };
  },
  methods: {
    async triggerExport() {
      this.message = '';
      this.exporting = true;
      try {
        const token = localStorage.getItem('token');
        const res = await axios.post('http://localhost:5000/api/student/export', {}, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.message = res.data.message + ' Click "Download Latest Export" in a few seconds.';
        this.messageType = 'success';
      } catch (err) {
        this.message = err.response?.data?.error || 'Failed to trigger export.';
        this.messageType = 'danger';
      } finally {
        this.exporting = false;
      }
    },

    async downloadExport() {
      this.message = '';
      this.downloading = true;
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('http://localhost:5000/api/student/export/download', {
          headers: { Authorization: `Bearer ${token}` },
          responseType: 'blob'
        });

        // Create a download link and click it
        const url = window.URL.createObjectURL(new Blob([res.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', 'placement_history.csv');
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
        this.message = 'CSV downloaded successfully!';
        this.messageType = 'success';
      } catch (err) {
        if (err.response?.status === 404) {
          this.message = 'No export found. Please generate one first.';
        } else {
          this.message = 'Download failed. Please try again.';
        }
        this.messageType = 'danger';
      } finally {
        this.downloading = false;
      }
    }
  }
};
</script>
