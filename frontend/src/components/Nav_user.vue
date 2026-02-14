<template>
  <div id="app">
    <nav
      class="main-nav"
      v-if="
        [
          '/dashboard',
          '/my_reservation',
          '/room_detail',
          '/signin',
          '/signup',
        ].includes(route.path)
      "
    >
      <div class="duck_logo-wrapper">
        <router-link to="/dashboard" class="nav-logo">
          <img
            src="../assets/duck.png"
            alt="Dashboard Icon"
            class="icon-img size-duck"
          />
        </router-link>
      </div>
      <router-link to="/dashboard">Dashboard</router-link>
      <router-link to="/my_reservation">My Reservation</router-link>

      <div class="icon_logo-wrapper">
        <router-link to="/dashboard" class="nav-logo">
          <img
            src="../assets/bell.png"
            alt="Bell Icon"
            class="icon-img size-bell"
          />
        </router-link>

        <div class="dropdown">
          <a
            href="#"
            class="nav-logo dropdown-toggle"
            data-bs-toggle="dropdown"
            role="button"
            aria-expanded="false"
          >
            <img
              src="../assets/profile.png"
              alt="Profile Icon"
              class="icon-img size-profile"
            />
          </a>
          
          <ul class="dropdown-menu dropdown-menu-end shadow border-0">
            
            <template v-if="isLoggedIn">
              <li>
                <span class="dropdown-item-text fw-bold text-center">
                  Hi, {{ userName }}
                </span>
              </li>
              <li><hr class="dropdown-divider" /></li>
              <li>
                <a
                  class="dropdown-item text-red"
                  href="#"
                  @click.prevent="logout"
                >
                  Logout
                </a>
              </li>
            </template>

            <template v-else>
              <li>
                <router-link class="dropdown-item text-blue" to="/signin">
                  Sign In
                </router-link>
              </li>
              <li>
                <router-link class="dropdown-item text-blue" to="/signup">
                  Sign Up
                </router-link>
              </li>
            </template>

          </ul>
        </div>
      </div>
    </nav>
    <router-view />
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const isLoggedIn = ref(true); 
const userName = ref("Somchai");

const logout = () => {
  console.log("Logging out...");
  isLoggedIn.value = false;
  router.push("/signin");
};
</script>

<style scoped>
.text-blue {
  color: #4c81e7 !important;
  font-weight: 600;
  background-color: transparent !important;
  border: none !important;
}

.text-blue:hover,
.text-blue:focus,
.text-blue:active {
  color: #3a6bc5 !important;
  background-color: transparent !important;
  text-decoration: underline !important;
  border: none !important;
  outline: none !important;
  box-shadow: none !important;
}

.text-red {
  color: #dc3545 !important;
  font-weight: 600;
  background-color: transparent !important;
  border: none !important;
}

.text-red:hover,
.text-red:focus,
.text-red:active {
  color: #bb2d3b !important;
  background-color: transparent !important;
  text-decoration: underline !important;
  border: none !important;
  outline: none !important;
  box-shadow: none !important;
}

.dropdown-toggle::after {
  display: none;
}

.dropdown-item-text {
  color: #333;
  font-size: 16px;
  padding: 8px 16px;
  display: block;
}
</style>