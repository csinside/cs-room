<template>
  <nav class="main-nav">
    <div class="nav-container">
      <div class="left-group">
        <router-link to="/dashboard" class="logo-link">
          <img
            src="../assets/duck.png"
            alt="Dashboard Icon"
            class="duck-icon"
          />
        </router-link>

        <div class="menu-items hidden md:flex">
          <router-link to="/dashboard" class="nav-link">
            Dashboard
          </router-link>
          <router-link to="/main_calendar" class="nav-link">
            Main Calendar
          </router-link>
          <router-link to="/my_reservation" class="nav-link">
            My Reservation
          </router-link>
          <router-link to="/approval_request" class="nav-link">
            Approval Request
          </router-link>
        </div>
      </div>

      <div class="right-group">
        <div class="dropdown">
          <a
            href="#"
            class="profile-btn"
            data-bs-toggle="dropdown"
            aria-expanded="false"
          >
            <img
              src="../assets/profile.png"
              alt="Profile Icon"
              class="profile-img"
            />
          </a>

          <ul
            class="dropdown-menu dropdown-menu-end shadow-lg border-0 mt-3 rounded-4 p-2"
            style="min-width: 220px"
          >
            <template v-if="isLoggedIn">
              <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                <span class="fw-bold text-dark" style="white-space: pre-line">{{
                  userName
                }}</span>
              </li>
              <li>
                <a
                  class="dropdown-item text-danger fw-bold rounded px-3"
                  href="#"
                  @click.prevent="logout"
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
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth";

const router = useRouter();
const { currentRole: authRole, logout: authLogOut } = useAuth();

// --- 1. จัดการเรื่อง Role และสถานะ Login ---
const userRoleRef = ref(localStorage.getItem("userRole") || "guest");
const currentRole = computed(() => authRole?.value || userRoleRef.value);

const isLoggedIn = computed(() => {
  return (
    localStorage.getItem("user_token") ||
    (currentRole.value && currentRole.value !== "guest")
  );
});

// --- 2. จัดการดึงชื่อและ Role เพื่อแสดงใน Dropdown ---
const userName = computed(() => {
  const labels = {
    admin: "ADMIN",
    professor: "PROFESSOR",
    unverified: "UNVERIFIED USER",
    user: "STUDENT",
  };

  const userNameFromStorage = localStorage.getItem("userName");
  const roleLabel = labels[currentRole.value] || "PROFESSOR";

  // ถ้ามีชื่อในระบบ ให้แสดง Role ขึ้นบรรทัดใหม่ตามด้วยชื่อ
  if (userNameFromStorage) {
    return `${roleLabel}\n${userNameFromStorage}`;
  }

  // ถ้ายังไม่มีชื่อ ให้แสดงแค่ Role
  return roleLabel;
});

// --- 3. ฟังก์ชัน Logout ---
const logout = () => {
  authLogOut();
  router.push("/signin");
  window.location.href = "/signin";
};
</script>

<style scoped>
@import "@/css/navbar.css";
</style>
