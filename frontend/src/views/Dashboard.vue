<template>
  <div class="page-container">
    <div class="dashboard-card">
      <h1>Dashboard</h1>
    </div>
  </div>
</template>

<script setup></script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600&display=swap");

* {
  box-sizing: border-box;
}

.page-container {
  font-family: "Inter", sans-serif;
  position: relative;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-top: 120px;
  padding-left: 110px;
  padding-right: 110px;
}
.dashboard-card {
  position: relative;
  width: 100%;
  background: gray;
}
</style>
