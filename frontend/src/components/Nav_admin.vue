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
              <img src="@/assets/bell.png" alt="Bell Icon" class="bell-icon" />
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

// --- 2. จัดการเรื่องกระดิ่งแจ้งเตือน ---
const hasNewNotification = ref(true);

const clearNotification = () => {
  hasNewNotification.value = false;
};

const notifications = ref([
  {
    id: 1,
    message: "New user registration pending approval.",
    time: "10 minutes ago",
    colorClass: "bg-warning",
  },
  {
    id: 2,
    message: "Room CSB100 was successfully created.",
    time: "1 hour ago",
    colorClass: "bg-success",
  },
  {
    id: 3,
    message: "System error reported in Room 404.",
    time: "Yesterday",
    colorClass: "bg-danger",
  },
  {
    id: 4,
    message: "Teacher1 requested Studio 404.",
    time: "2 days ago",
    colorClass: "bg-warning",
  },
  {
    id: 5,
    message: "System backup completed successfully.",
    time: "3 days ago",
    colorClass: "bg-success",
  },
  {
    id: 6,
    message: "Please review the weekly usage report.",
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

// --- 3. ฟังก์ชัน Logout ---
const handleLogout = () => {
  authLogOut();
  router.push("/signin");
  window.location.href = "/signin";
};
</script>

<style scoped>
@import "@/css/navbar.css";
</style>
