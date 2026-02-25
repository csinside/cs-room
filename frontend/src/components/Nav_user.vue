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
          <router-link to="/my_reservation" class="nav-link">
            My Reservation
          </router-link>
        </div>
      </div>

      <div class="right-group">
        <div class="dropdown">
          <a
            href="#"
            class="icon-btn"
            data-bs-toggle="dropdown"
            aria-expanded="false"
            data-bs-display="static"
            @click.prevent="clearNotification"
          >
            <div class="relative">
              <img src="../assets/bell.png" alt="Bell Icon" class="bell-icon" />
              <span v-if="hasNewNotification" class="noti-dot"></span>
            </div>
          </a>

          <ul
            class="dropdown-menu dropdown-menu-end shadow-lg border-0 mt-3 rounded-4 p-0 notification-menu"
          >
            <div
              class="p-3 border-bottom d-flex justify-content-between align-items-center bg-white rounded-top-4"
            >
              <h6 class="mb-0 fw-bold fs-5">Notifications</h6>
              <a href="#" class="text-primary text-decoration-none small"
                >Mark all as read</a
              >
            </div>

            <div class="notification-list">
              <li
                v-for="noti in notifications"
                :key="noti.id"
                class="notification-item p-3 border-bottom"
              >
                <a
                  href="#"
                  class="text-decoration-none d-flex align-items-start"
                >
                  <div
                    class="icon-circle text-white me-3"
                    :class="noti.colorClass"
                  >
                    <i class="fas" :class="noti.icon"></i>
                  </div>
                  <div>
                    <p class="mb-1 text-dark text-sm fw-medium">
                      {{ noti.message }}
                    </p>
                    <small class="text-primary fw-bold">{{ noti.time }}</small>
                  </div>
                </a>
              </li>
            </div>

            <div class="p-2 text-center border-top bg-light rounded-bottom-4">
              <a
                href="#"
                class="text-decoration-none text-primary fw-bold text-sm"
                >See all notifications</a
              >
            </div>
          </ul>
        </div>

        <div class="dropdown">
          <a
            href="#"
            class="profile-btn"
            data-bs-toggle="dropdown"
            aria-expanded="false"
            data-bs-display="static"
          >
            <img
              src="../assets/profile.png"
              alt="Profile Icon"
              class="profile-img"
            />
          </a>

          <ul
            class="dropdown-menu dropdown-menu-end shadow-lg border-0 mt-3 rounded-4 p-2"
          >
            <template v-if="isLoggedIn">
              <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                <small class="text-muted d-block">Welcome,</small>
                <span class="fw-bold text-dark">{{ userName }}</span>
              </li>
              <template v-if="currentRole === 'unverified'">
                <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                  <router-link class="dropdown-item rounded px-3" to="/verify"
                    >verify your account</router-link
                  >
                </li>
              </template>
              <template v-else>
                <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                  Verified
                </li>
              </template>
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
              <li>
                <router-link class="dropdown-item rounded px-3" to="/signup"
                  >Sign Up</router-link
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
import { ref, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth";

const router = useRouter();
const { currentUser, logout: authLogOut } = useAuth();

// computed is a vue reactive function
const isLoggedIn = computed(() => {
  return localStorage.getItem("userRole") && currentRole.value !== "guest";
});

const userRoleRef = ref(localStorage.getItem("userRole") || "guest");
const currentRole = computed(() => userRoleRef.value);

// This is reactive! As soon as fetchProfile() finishes,
// this name updates instantly in the UI.
const userName = computed(() => {
  // If we have the actual username from the API, use it
  //return localStorage.getItem("userName");

  // Fallback labels based on role if email isn't loaded yet
  const labels = {
    admin: "Admin",
    teacher: "Teacher",
    unverified: "Unverified",
    user: "Student",
  };
  return (
    localStorage.getItem("userName") + " " + labels[currentRole.value] ||
    "Guest"
  );
});

// --- เพิ่มระบบแจ้งเตือนตรงนี้ ---
// สมมติว่ามีแจ้งเตือนใหม่เข้ามา (ของจริงอาจจะดึงค่าตั้งต้นมาจาก API)
const hasNewNotification = ref(true);

// ฟังก์ชันเมื่อกดที่กระดิ่ง
const clearNotification = () => {
  hasNewNotification.value = false; // ปิดจุดแดง
  // TODO: ถ้ามี API สำหรับเคลียร์แจ้งเตือน (Mark as read) ให้ใส่ตรงนี้ได้เลย
  // api.post('/notifications/mark-read');
};

// 🌟 เพิ่ม: ข้อมูลจำลองสำหรับการแจ้งเตือน 🌟
const notifications = ref([
  {
    id: 1,
    message: "Your reservation for Room CSB100 is confirmed.",
    time: "10 minutes ago",
    icon: "fa-check",
    colorClass: "bg-success",
  },
  {
    id: 2,
    message: "Admin has approved your request for Studio 404.",
    time: "1 hour ago",
    icon: "fa-thumbs-up",
    colorClass: "bg-primary",
  },
  {
    id: 3,
    message: "Meeting room MTG301 is under maintenance.",
    time: "Yesterday",
    icon: "fa-exclamation-triangle",
    colorClass: "bg-warning",
  },
]);

const logout = () => {
  isLoggedIn.value = false;
  authLogOut();
  router.push("/signin");
  window.location.href = "/signin";
};
</script>

<style>
@import "@/css/navbar.css";
</style>
