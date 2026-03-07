<template>
  <div id="app">
    <NavAdmin v-if="currentRole === 'admin'" />

    <NavTeacher v-else-if="currentRole === 'professor'" />

    <NavUser v-else />

    <main>
      <router-view />
    </main>

    <!-- <div class="dev-tools-panel">
      <div class="card border-0 shadow-sm">
        <div class="card-header bg-dark text-white py-1 px-3">
          <small class="fw-bold">🛠 Dev Tools (Role Switcher)</small>
        </div>
        <div class="card-body p-2">
          <div class="d-flex align-items-center justify-content-between mb-2">
            <small class="text-muted">Current Role:</small>
            <span class="badge bg-primary text-uppercase">{{ currentRole || 'GUEST' }}</span>
          </div>
          
          <div class="btn-group w-100 btn-group-sm" role="group">
            <button 
              @click="setRole('user')" 
              class="btn btn-outline-secondary"
              :class="{ active: currentRole === 'user' }"
            >User</button>
            
            <button 
              @click="setRole('teacher')" 
              class="btn btn-outline-secondary"
              :class="{ active: currentRole === 'teacher' }"
            >Teacher</button>
            
            <button 
              @click="setRole('admin')" 
              class="btn btn-outline-primary"
              :class="{ active: currentRole === 'admin' }"
            >Admin</button>
          </div>
          
          <button @click="logout()" class="btn btn-danger btn-sm w-100 mt-2">
            <i class="fas fa-sign-out-alt me-1"></i> Logout (Clear)
          </button>
        </div>
      </div>
    </div> -->

  </div>
</template>

<script setup>
// 1. เรียกใช้ Composable ที่เราสร้างไว้
import { useAuth } from "@/services/useAuth";
import { onMounted } from 'vue';
import { fetchCsrfToken } from '@/services/api';

// 2. Import Navbar ของแต่ละ Role เข้ามา
import NavAdmin from "./components/Nav_admin.vue";
import NavTeacher from "./components/Nav_teacher.vue"; // สร้างไฟล์นี้หรือยัง? ถ้ายังให้ใช้ NavUser แทนไปก่อน
import NavUser from "./components/Nav_user.vue";       // หรือชื่อไฟล์ Nav_main.vue แล้วแต่คุณตั้ง

// 3. ดึงค่า Role และฟังก์ชันเปลี่ยน Role มาใช้
const { currentRole, setRole, logout } = useAuth();

// Fetch the CSRF token immediately when the app loads
onMounted(() => {
  fetchCsrfToken();
});
</script>

<style scoped>
/* จัดหน้าจอหลัก */
#app {
  font-family: 'Inter', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  min-height: 100vh;
  background-color: #f5f5f5;
}

/* ตกแต่ง Dev Tools Panel ให้ลอยอยู่มุมขวาล่าง */
.dev-tools-panel {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 9999; /* ให้ลอยทับทุกอย่าง */
  width: 250px;
  opacity: 0.9;
  transition: opacity 0.3s;
}

.dev-tools-panel:hover {
  opacity: 1;
}

.card {
  border-radius: 10px;
  overflow: hidden;
}

/* ปรับฟอนต์ให้เล็กหน่อยสำหรับ Dev Tools */
.dev-tools-panel small, 
.dev-tools-panel .btn {
  font-size: 0.85rem;
}
</style>
