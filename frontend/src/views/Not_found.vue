<template>
  <div class="not-found-container">
    <div class="not-found-content animate-pop">
      <div class="icon-wrapper mb-4">
        <!-- <i class="fas fa-door-closed"></i> -->
         <img src="@/assets/duck-sleep.png" alt="Duck Sleeping Icon" class="duck-sleep">
      </div>

      <h1 class="error-code">404</h1>
      <h3 class="error-title">Page Not Found</h3>
      <p class="error-description text-secondary">
        Sorry, we couldn't find the room or page you're looking for. <br />
        The link might be broken, or the page may have been removed.
      </p>

      <router-link to="/dashboard" class="btn btn-primary btn-home mt-3">
        <i class="fas fa-home me-2"></i> Back to Dashboard
      </router-link>
    </div>
  </div>
</template>

<script setup>
// No complex logic needed here.
// Vue Router handles the navigation via <router-link>
</script>

<style scoped>
.not-found-container {
  min-height: 100vh;
  width: 100%;
  background-color: #f5f5f5; /* Matches your main background color */
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.not-found-content {
  background: white;
  padding: 20px 40px 50px 40px;
  border-radius: 24px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
  text-align: center;
  max-width: 600px;
  width: 100%;
}

.icon-wrapper i {
  font-size: 70px;
  color: #acacac; /* Soft grey color */
}

.error-code {
  font-size: 80px;
  font-weight: 900;
  color: #4c67eb; /* Your primary blue color */
  margin: 0;
  line-height: 1;
}

.error-title {
  font-weight: 700;
  color: #333;
  margin-top: 15px;
  margin-bottom: 15px;
}

.error-description {
  font-size: 16px;
  line-height: 1.6;
}

.btn-home {
  background-color: #4c67eb;
  border: none;
  padding: 12px 30px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  transition: all 0.3s ease;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.btn-home:hover {
  background-color: #3b52c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 103, 235, 0.3);
  color: white;
}

/* Slight bouncing animation on load */
.animate-pop {
  animation: popIn 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.duck-sleep {
  width: 300px;
  height: 200px;
  object-fit: contain;
  display: block;
  margin: 0 auto;
}

@keyframes popIn {
  0% {
    transform: scale(0.9);
    opacity: 0;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}
</style>
