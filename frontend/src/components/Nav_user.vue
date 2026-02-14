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
        <router-link to="/dashboard" class="icon-btn">
          <div class="relative">
            <img src="../assets/bell.png" alt="Bell Icon" class="bell-icon" />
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
              src="../assets/profile.png"
              alt="Profile Icon"
              class="profile-img"
            />
          </a>

          <ul
            class="dropdown-menu dropdown-menu-end shadow-lg border-0 mt-3 rounded-4 p-2 animate-slide"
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
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();
const isLoggedIn = ref(false);
const userName = ref("");

onMounted(() => {
  const role = localStorage.getItem("userRole");

  if (role) {
    isLoggedIn.value = true;
    if (role === 'user') {
      userName.value = "Student1";
    } else if (role === 'teacher') {
      userName.value = "Teacher1";
    } else if (role === 'admin') {
      userName.value = "Admin1";
    }
  } else {
    isLoggedIn.value = false;
    userName.value = "";
  }
});

const logout = () => {
  isLoggedIn.value = false;
  localStorage.removeItem("userRole");
  router.push("/signin");
};
</script>

<style>
@import "@/css/navbar.css";
</style>
