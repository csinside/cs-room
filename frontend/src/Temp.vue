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

<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&family=Montserrat:ital,wght@0,100..900;1,100..900&display=swap');

* {
  font-family: "Montserrat", sans-serif;
  /* font-family: "Inter", sans-serif; */
}

.main-nav {
  position: relative; 
  display: flex;
  align-items: center;
  height: 65px;      
  padding: 0 20px;
  background: linear-gradient(to right, #004EE1 0%, #009FC2 100%);
}

.duck_logo-wrapper {
  justify-content: center;
  width: 60px; 
  height: 100%;
}

.icon_logo-wrapper {
  display: flex;
  gap: 15px;
  margin-left: auto; 
  margin-right: 30px;
}

.main-nav a {
  margin: 0 10px;
  padding: 1%;
  color: #ffffff;
  text-decoration: none;
  font-weight: 300;
  transition: all 0.4s cubic-bezier(0.15, 0.885, 0.1, 1);
}

.main-nav a:hover:not(.router-link-active) {
  transform: translateY(-1px); 
  color: #fffa; 
  transition: all 0.4s cubic-bezier(0.25, 1, 0.3, 2);
}

.main-nav a.router-link-active {
  border: 1px solid #ffffff;    
  background-color: #ffffff25;
  padding: 5px 10px;             
  border-radius: 25px;     
  display: inline-block; /* กรอบกว้างเท่ากับตัวหนังสือ */
}

.size-duck {
  width: 50px;       
  height: 50px;
}

.size-bell {
  width: 20px;       
  height: 20px;
}

.size-profile {
  width: 30px;       
  height: 30px;
}

.icon-img {
  position: absolute; 
  top: 50%;           
  transform: translateY(-50%); /* ดึงรูปกลับขึ้นมาครึ่งหนึ่งเพื่อให้กึ่งกลางพอดี */

  object-fit: contain; 
  cursor: pointer;
  transition: transform 0.2s ease;
  z-index: 10;     
}

.duck-img:hover,
.icon-img:hover {
  transform: translateY(-50%) scale(1.1); 
}

.nav-logo.router-link-active {
  border: none !important;
  background-color: transparent !important;
  margin: 0%;
}

</style>