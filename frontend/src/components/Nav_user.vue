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

        <div class="menu-items desktop-menu">
          <router-link to="/dashboard" class="nav-link">
            Dashboard
          </router-link>
          <router-link to="/calendar" class="nav-link"> Calendar </router-link>
          <router-link to="/my_reservation" class="nav-link">
            My Reservation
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
            data-bs-display="static"
          >
            <img
              v-if="userProfileImage"
              :src="userProfileImage"
              alt="Profile Icon"
              class="profile-img"
            />
            <div v-else class="profile-img default-avatar">
              {{ userInitials }}
            </div>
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

              <template v-if="currentRole === 'unverified'">
                <li class="px-1 py-1 text-center mb-2">
                  <router-link
                    class="btn-verify text-decoration-none fw-bold"
                    to="/verify"
                    >Verify Your Account</router-link
                  >
                </li>
              </template>

              <template v-else>
                <li class="px-1 py-1 text-center mb-2">
                  <span class="btn-verified fw-bold">
                    <img
                      src="../assets/correct.png"
                      alt="Approve"
                      class="fas me-1"
                      style="width: 20px; height: 20px"
                    />
                    Verified
                  </span>
                </li>
              </template>

              <li>
                <a
                  class="dropdown-item text-danger fw-bold rounded px-3 py-2"
                  href="#"
                  @click.prevent="logout"
                >
                  <i class="fas fa-sign-out-alt me-2"></i>
                  Logout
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
        <button class="mobile-menu-btn" @click="toggleMobileMenu">
          <i :class="isMobileMenuOpen ? 'fas fa-times' : 'fas fa-bars'"></i>
        </button>
      </div>
    </div>
    <div class="mobile-menu" :class="{ open: isMobileMenuOpen }">
      <router-link
        to="/dashboard"
        class="mobile-nav-link"
        @click="closeMobileMenu"
      >
        Dashboard
      </router-link>
      <router-link
        to="/calendar"
        class="mobile-nav-link"
        @click="closeMobileMenu"
      >
        Calendar
      </router-link>
      <router-link
        to="/my_reservation"
        class="mobile-nav-link"
        @click="closeMobileMenu"
      >
        My Reservation
      </router-link>
    </div>
  </nav>

  <div style="height: 70px"></div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth";
import Cookies from "js-cookie";

const router = useRouter();
const { logout: authLogOut } = useAuth();

const isMobileMenuOpen = ref(false);

const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value;
};

const closeMobileMenu = () => {
  isMobileMenuOpen.value = false;
};

// computed is a vue reactive function
const isLoggedIn = computed(() => {
  //return localStorage.getItem("userRole") && currentRole.value !== "guest";
  return Cookies.get("userRole") && currentRole.value !== "guest";
});

//const userRoleRef = ref(localStorage.getItem("userRole") || "guest");
const userRoleRef = ref(Cookies.get("userRole") || "guest");
const currentRole = computed(() => userRoleRef.value);

// This is reactive! As soon as fetchProfile() finishes,
// this name updates instantly in the UI.
const userName = computed(() => {
  const labels = {
    admin: "ADMIN",
    professor: "PROFESSOR",
    unverified: "UNVERIFIED USER",
    user: "STUDENT",
  };

  //const userNameFromStorage = localStorage.getItem("userName");
  const userNameFromStorage = Cookies.get("userName");
  const roleLabel = labels[currentRole.value];

  if (userNameFromStorage) {
    return `${roleLabel}\n${userNameFromStorage}`;
  }
  return roleLabel || "GUEST";
});
const userProfileImage = computed(() => {
  //return localStorage.getItem("userProfileImage") || null;
  return Cookies.get("userProfileImage") || null;
});
const userInitials = computed(() => {
  //const name = localStorage.getItem("userName");
  //const email = localStorage.getItem("userEmail"); // เผื่อกรณีไม่มีชื่อ ให้ใช้อีเมลแทน
  const name = Cookies.get("userName");
  const email = Cookies.get("userEmail"); // เผื่อกรณีไม่มีชื่อ ให้ใช้อีเมลแทน

  let text = name || email || "US"; // ถ้าไม่มีทั้งคู่ ให้ใช้คำว่า US (User)
  text = text.trim().toUpperCase();

  const words = text.split(" ").filter((w) => w.length > 0);

  if (words.length >= 2) {
    return words[0][0] + words[1][0];
  } else if (text.length >= 2) {
    return text.substring(0, 2);
  }

  return text.substring(0, 1);
});

const logout = () => {
  authLogOut();
  router.push("/signin");
  window.location.href = "/signin";
};
</script>

<style>
@import "@/css/navbar.css";

.btn-verify {
  background-color: #f36f45;
  color: white !important;
  border-radius: 8px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  transition: background-color 0.2s;
}

.btn-verify:hover,
.btn-verify:active {
  background-color: #d65a32;
}

.btn-verified {
  background-color: #55c02b;
  color: white;
  border-radius: 8px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
}
</style>
