<template>
  <div id="app">
    <nav class="main-nav" v-if="['/login', '/register'].includes(route.path)">
      <router-link to="/login">Login</router-link> |
      <router-link to="/register">Register</router-link>
    </nav>

    <router-view />
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router';
const route = useRoute(); 
</script>

<style>
.main-nav {
  padding: 20px;
  text-align: center;
  background: #f4f4f4;
}

.main-nav a {
  margin: 0 10px;
  color: #42b983;
  text-decoration: none;
  font-weight: bold;
}

.main-nav a.router-link-active {
  text-underline-offset: 5px;
  text-decoration: underline;
}
</style>