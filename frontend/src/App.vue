<template>
  <div id="app">
    <NavAdmin v-if="currentRole === 'admin'" />
    <NavTeacher v-else-if="currentRole === 'teacher'" />
    <NavUser v-else />
    <main>
      <router-view />
    </main>

    <div class="dev-tools">
      <small
        >Current Role: <b>{{ currentRole }}</b></small
      >
      <div class="btn-group">
        <button
          @click="switchRole('user')"
          :class="{ active: currentRole === 'user' }"
        >
          User
        </button>
        <button
          @click="switchRole('teacher')"
          :class="{ active: currentRole === 'teacher' }"
        >
          Teacher
        </button>
        <button
          @click="switchRole('admin')"
          :class="{ active: currentRole === 'admin' }"
        >
          Admin
        </button>
        <button @click="switchRole('')" class="clear-btn">Logout</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
import NavAdmin from "./components/Nav_admin.vue";
import NavTeacher from "./components/Nav_teacher.vue";
import NavUser from "./components/Nav_user.vue";

const route = useRoute();
// ดึง Role จาก LocalStorage ถ้าไม่มีให้เป็นค่าว่าง (Guest)
const currentRole = ref(localStorage.getItem("userRole") || "");

// คอยดูว่าถ้ามีการ Login/Logout เปลี่ยนหน้า ให้ update role ทันที
watch(
  () => route.path,
  () => {
    currentRole.value = localStorage.getItem("userRole") || "";
  },
);

// 🔥 ฟังก์ชันสำหรับปุ่ม Dev Tools
const switchRole = (role) => {
  if (role) {
    localStorage.setItem("userRole", role);
  } else {
    localStorage.removeItem("userRole");
  }
  // ต้อง Reload หน้าเว็บเพื่อให้ Navbar เปลี่ยนตาม
  window.location.reload();
};
</script>

<style scoped>
/* สไตล์ปุ่มลอยมุมขวาล่าง */
.dev-tools {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: rgba(0, 0, 0, 0.8);
  padding: 15px;
  border-radius: 10px;
  color: white;
  z-index: 9999;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
  font-family: sans-serif;
}
.btn-group {
  display: flex;
  gap: 5px;
  margin-top: 5px;
}
.dev-tools button {
  padding: 5px 10px;
  cursor: pointer;
  border: 1px solid #555;
  background: #333;
  color: #fff;
  border-radius: 4px;
}
.dev-tools button.active {
  background: #004ee1;
  border-color: #004ee1;
  font-weight: bold;
}
.dev-tools button.clear-btn {
  background: #dc3545;
}
</style>
