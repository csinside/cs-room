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
          <router-link to="/approval_request" class="nav-link">
            Approval Request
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
                v-for="noti in displayedNotifications"
                :key="noti.id"
                class="notification-item p-3 border-bottom"
              >
                <a
                  href="#"
                  class="text-decoration-none d-flex align-items-start"
                >
                  <div class="status-dot me-3" :class="noti.colorClass"></div>

                  <div>
                    <p class="mb-1 text-dark text-sm fw-medium">
                      {{ noti.message }}
                    </p>
                    <small class="text-muted">{{ noti.time }}</small>
                  </div>
                </a>
              </li>
            </div>

            <div
              class="p-2 text-center border-top bg-light rounded-bottom-4"
              v-if="notifications.length > 5"
            >
              <a
                href="#"
                class="text-decoration-none text-primary fw-bold text-sm"
                @click.stop.prevent="toggleShowAll"
              >
                {{
                  showAllNotifications ? "Show less" : "See all notifications"
                }}
              </a>
            </div>
          </ul>
        </div>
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
          >
            <template v-if="isLoggedIn">
              <li class="px-3 py-2 text-center bg-gray-50 rounded mb-2">
                <small class="text-muted d-block">Welcome,</small>
                <span class="fw-bold text-dark">{{ userName }}</span>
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
                <router-link class="dropdown-item rounded px-3" to="/signin">Sign In</router-link>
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
const isLoggedIn = ref(true); // Teacher เข้ามาหน้านี้แปลว่าต้อง Login แล้ว
const userName = ref("Teacher1"); // Default Mock name
const hasNewNotification = ref(true); // ตั้งค่าเริ่มต้นให้มีจุดแดง

const clearNotification = () => {
  hasNewNotification.value = false; // ปิดจุดแดงเมื่อกด
};

const notifications = ref([
  {
    id: 1,
    message: "New approval request for Room CSB100.",
    time: "10 minutes ago",
    colorClass: "bg-success",
  },
  {
    id: 2,
    message: "Meeting room MTG301 is under maintenance.",
    time: "Yesterday",
    colorClass: "bg-danger",
  },
  {
    id: 3,
    message: "System maintenance scheduled for tonight.",
    time: "Yesterday",
    colorClass: "bg-warning",
  },
  {
    id: 4,
    message: "Approval request for LAB202 is pending.",
    time: "2 days ago",
    colorClass: "bg-warning",
  },
  {
    id: 5,
    message: "Welcome to CS Room Reservation!",
    time: "3 days ago",
    colorClass: "bg-primary",
  },
  {
    id: 6,
    message: "Please review the new policy updates.",
    time: "1 week ago",
    colorClass: "bg-primary",
  },
]);

const showAllNotifications = ref(false);

const toggleShowAll = () => {
  showAllNotifications.value = !showAllNotifications.value;
};

const displayedNotifications = computed(() => {
  if (showAllNotifications.value) {
    return notifications.value;
  }
  return notifications.value.slice(0, 5);
});

const { logout:authLogOut } = useAuth();

onMounted(() => {
  // เช็คเพื่อความชัวร์ (เผื่ออนาคตมีการเปลี่ยน Logic)
  const role = localStorage.getItem("userRole");
  if (role === 'teacher') {
    userName.value = "Teacher1";
  }
});

const logout = () => {
  isLoggedIn.value = false;
  authLogOut();
  router.push("/signin");
};
</script>

<style>
@import "@/css/navbar.css";
</style>