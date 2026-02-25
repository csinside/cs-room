<template>
  <nav class="main-nav">
    <div class="nav-container">
      <div class="left-group">
        <router-link to="/dashboard" class="logo-link">
          <img src="@/assets/duck.png" alt="Dashboard Icon" class="duck-icon" />
        </router-link>

        <div class="menu-items hidden md:flex">
          <router-link to="/dashboard" class="nav-link">
            Dashboard
          </router-link>

          <router-link to="/my_reservation" class="nav-link">
            My Reservation
          </router-link>

          <router-link
            to="/create_room"
            class="nav-link"
            :class="{
              'router-link-active': ['CreateRoom', 'EditRoom'].includes(
                $route.name,
              ),
            }"
          >
            Manage Room
          </router-link>

          <router-link to="/approval_request" class="nav-link">
            Approval Request
          </router-link>
        </div>
      </div>

      <div class="right-group">
        <router-link to="/dashboard" class="icon-btn" @click="clearNotification">
          <div class="relative">
            <img src="@/assets/bell.png" alt="Bell Icon" class="bell-icon" />
            <span v-if="hasNewNotification" class="noti-dot"></span>
          </div>
        </router-link>

        <div class="dropdown">
          <a
            href="#"
            class="profile-btn"
            data-bs-toggle="dropdown"
            aria-expanded="false"
          >
            <img
              src="@/assets/profile.png"
              alt="Profile Icon"
              class="profile-img"
            />
          </a>

          <ul
            class="dropdown-menu dropdown-menu-end shadow-lg border-0 mt-3 rounded-4 p-2"
          >
            <template v-if="currentRole">
              <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                <small class="text-muted d-block">Admin Account</small>
                <span class="fw-bold text-dark">Admin</span>
              </li>
              <li>
                <a
                  class="dropdown-item text-danger fw-bold rounded px-3"
                  href="#"
                  @click.prevent="handleLogout"
                >
                  <i class="fas fa-sign-out-alt me-2"></i>Logout
                </a>
              </li>
            </template>
            <template v-else>
              <li>
                <router-link class="dropdown-item rounded px-3" to="/signin"
                  >Sign In</router-link
                >
              </li>
            </template>
          </ul>
        </div>
      </div>
    </div>
  </nav>

  <div style="height: 70px"></div>
</template>

<script setup>
import { ref, computed } from "vue"; // เพิ่ม import ref, computed
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth";

const router = useRouter();
// ดึง currentRole ออกมาจาก useAuth ด้วย (ถ้าใน useAuth มีให้ใช้)
const { currentRole: authRole, logout: authLogOut } = useAuth(); 

// --- 1. จัดการเรื่อง Role และสถานะ Login ---
const userRoleRef = ref(localStorage.getItem("userRole") || "guest");
const currentRole = computed(() => authRole?.value || userRoleRef.value);

const isLoggedIn = computed(() => {
  return localStorage.getItem("user_token") || (currentRole.value && currentRole.value !== "guest");
});

// --- 2. จัดการเรื่องกระดิ่งแจ้งเตือน ---
const hasNewNotification = ref(true); // ตั้งค่าเริ่มต้นให้มีจุดแดง

const clearNotification = () => {
  hasNewNotification.value = false; // ปิดจุดแดงเมื่อกด
};

// --- 3. ฟังก์ชัน Logout ---
const handleLogout = () => {
  // ไม่ต้องแก้ค่า isLoggedIn.value โดยตรงถ้าใช้ computed
  // ให้ลบ Token/Role ผ่าน authLogOut แล้วเตะออกได้เลย
  authLogOut();
  router.push("/signin");
  window.location.href = "/signin"; // บังคับรีเฟรชหน้าเพื่อให้ state ทั้งหมดคลีน
};
</script>

<style scoped>
/* ใช้ scoped เพื่อไม่ให้ตีกับ nav อื่น หรือจะ import ก็ได้ */
@import "@/css/navbar.css";
</style>
