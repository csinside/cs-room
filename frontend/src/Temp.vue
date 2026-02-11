<template>
  <div id="app">
    <nav class="main-nav" v-if="['/login', '/register', '/dashboard', '/my_reservation', '/manage_room', '/approval_request'].includes(route.path)">
      <div class="duck_logo-wrapper">
        <router-link to="/dashboard" class="nav-logo">
          <img src="./assets/duck.png" alt="Dashboard Icon" class="icon-img size-duck" />
        </router-link>
      </div>
      <router-link to="/login">Login</router-link> 
      <router-link to="/register">Register</router-link> 
      <router-link to="/dashboard">Dashboard</router-link> 
      <router-link to="/my_reservation">My Reservation</router-link> 
      <router-link to="/manage_room">Manage Room</router-link> 
      <router-link to="/approval_request">Approveal Request</router-link> 
      <div class="icon_logo-wrapper">
        <router-link to="/dashboard" class="nav-logo">
          <img src="./assets/bell.png" alt="Bell Icon" class="icon-img size-bell" />
        </router-link>
        <router-link to="/dashboard" class="nav-logo">
          <img src="./assets/profile.png" alt="Profile Icon" class="icon-img size-profile" />
        </router-link>
      </div>
    </nav>
    <router-view />
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router';
const route = useRoute(); 
</script>

<style src="./assets/css/navbar.css"></style>
