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

//const userName = ref("");
//onMounted(() => {
//  const role = localStorage.getItem("userRole");
//  const role = currentRole.value;
//
//  if (role) {
//    isLoggedIn.value = true;
//    if (role === 'user') {
//      userName.value = "Student1";
//    } else if (role === 'teacher') {
//      userName.value = "Teacher1";
//    } else if (role === 'admin') {
//      userName.value = "Admin1";
//    } else if (role === 'unverified'){
//      userName.value = currentUser.value + "Unverified1";
//    }
//  } else {
//    isLoggedIn.value = false;
//    userName.value = "";
//  }
//});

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
