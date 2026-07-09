import os

BASE_DIR = r"c:\Users\amitd\Downloads\Placement_portal(MAD-ll)\frontend"

def write_file(rel_path, content):
    path = os.path.join(BASE_DIR, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')

files = {
    'src/router/index.js': '''
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // Routes will be added here
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
''',
    'src/api/index.js': '''
import axios from 'axios'

const apiClient = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Optional: Add request interceptors here for JWT tokens

export default apiClient
''',
    'src/main.js': '''
import { createApp } from 'vue'
import './style.css'
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap'
import App from './App.vue'
import router from './router'

const app = createApp(App)
app.use(router)
app.mount('#app')
''',
    'src/App.vue': '''
<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
      <div class="container">
        <a class="navbar-brand" href="#">Placement Portal</a>
      </div>
    </nav>
    <div class="container mt-4">
      <router-view></router-view>
    </div>
  </div>
</template>

<script setup>
</script>

<style>
</style>
'''
}

for path, content in files.items():
    write_file(path, content)

for d in ['src/assets', 'src/components', 'src/views']:
    write_file(os.path.join(d, '.gitkeep'), '')
