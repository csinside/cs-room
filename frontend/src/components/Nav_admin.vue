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
        <router-link to="/dashboard" class="icon-btn">
          <div class="relative">
            <img src="@/assets/bell.png" alt="Bell Icon" class="bell-icon" />
            <span class="noti-dot"></span>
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
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth"; // เรียกใช้ Composable

const router = useRouter();
const { logout: authLogOut } = useAuth();

// ฟังก์ชัน Logout ที่ถูกต้อง
//const handleLogout = () => {
//  setRole(""); // ล้างค่า Role ใน Global State และ LocalStorage
//  router.push("/signin"); // เด้งไปหน้า Login
//};

const handleLogout = () => {
  isLoggedIn.value = false;
  authLogOut();
  router.push("/signin");
};
</script>

<style scoped>
/* ใช้ scoped เพื่อไม่ให้ตีกับ nav อื่น หรือจะ import ก็ได้ */
@import "@/css/navbar.css";
</style>
