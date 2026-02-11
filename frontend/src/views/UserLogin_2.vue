<script setup>
import { ref } from "vue";

// Reactive state สำหรับฟอร์ม
const email = ref("");
const password = ref("");

// ฟังก์ชันจำลองการ Login
const handleLogin = () => {
  console.log("Logging in with:", email.value, password.value);
  alert(`Attempting login for: ${email.value}`);
};

const loginWithGoogle = () => {
  console.log(" Sign in with Google");
};

const loginWithGithub = () => {
  console.log("Login with GitHub");
};
</script>

<template>
  <div class="page-container">

    <div class="content-wrapper">
      <div class="text-section">
        <div class="title-group">
          <div class="top-row">
            <h1 class="cs-text">CS</h1>
            <h2 class="subtitle">ROOM</h2>
          </div>
          <div class="bottom-row">
            <h2 class="subtitle">RESERVATION</h2>
          </div>
        </div>
      </div>

      <div class="login-card">
        <h3 class="card-title">Sign In</h3>
        <p class="card-subtitle">Log in to manage your reservations</p>

        <form @submit.prevent="handleLogin" class="login-form">
          <div class="input-group">
            <input
              type="email"
              v-model="email"
              required
              placeholder="Email"
            />
          </div>

          <div class="input-group">
            <input
              type="password"
              v-model="password"
              required
              placeholder="Password"
            />
          </div>

          <button type="submit" class="btn-login">Login</button>

          <p class="signup-text">
            Don't have an account? <a href="#">Sign Up</a>
          </p>

          <div class="divider">
            <span>OR</span>
          </div>

          <button type="button" class="btn-social" @click="loginWithGoogle">
            <img src="@/assets/google_logo.png" alt="Google" width="20" />
            Sign in with Google
          </button>

          <button type="button" class="btn-social" @click="loginWithGithub">
            <img src="@/assets/GitHub_logo.png" alt="GitHub" width="20" />
            Sign in with GitHub
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<style>
body {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
</style>

<style scoped>
/* Reset & Fonts */
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600&display=swap");

* {
  box-sizing: border-box;
}

.page-container {
  position: relative;
  width: 100%;
  min-height: 100vh;

  background: url("@/assets/bg-image.png");
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;

  display: flex;
  align-items: center;
  justify-content: center;
  padding: 170px 150px;
  overflow-y: auto;

  font-family: "Inter", sans-serif;
}

/* --- Layout --- */
.content-wrapper {
  position: relative;
  z-index: 1;
  display: flex;

  width: fit-content;
  max-width: 100%;

  padding: 0px;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 86px;
}

/* --- Left Side Typography --- */
.text-section {
  flex: none;
  width: max-content;

  min-width: 300px;
  color: white;
  text-align: left;
}

.title-group {
  display: flex;
  align-items: flex-start;
  flex-direction: column;
  gap: 10px;
}

.top-row {
  display: flex;
  align-items: baseline;
  gap: 15px;
}

.cs-text {
  font-family: "Anton", sans-serif;
  font-size: 17rem;
  color: #ffef77;
  margin: 0;
  line-height: 1;
  text-shadow: 2px 2px 10px rgba(0, 0, 0, 0.1);
  letter-spacing: 7px;
}

.subtitle {
  font-family: "Anton", sans-serif;
  font-size: 6rem;
  color: white;
  margin: 0;
  line-height: 1;
  letter-spacing: 1px;
  font-weight: 300;
}

.login-card {
  width: 390px;
  height: 478px;
  
  display: flex;
  flex-direction: column;
  justify-content: center;

  padding: 38px;
  border-radius: 40px;
  background: rgba(255, 255, 255, 0);
  /* backdrop-filter: blur(2px);
  -webkit-backdrop-filter: blur(2px); */
  border: 3px solid #FFFEFC;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
  color: white;
  text-align: center;
}

.card-title {
  font-size: 2rem;
  font-weight: 600;
  color: white;
  margin-top: 0;
  margin-bottom: 16px;
}

.card-subtitle {
  font-size: 1rem;
  margin-top: 0;
  margin-bottom: 16px;
  opacity: 0.8;
  font-weight: 300;
}

/* --- Form Elements --- */
.input-group {
  margin-bottom: 20px;
  text-align: left;
}

.input-group label {
  display: block;
  font-size: 1rem;
  margin-bottom: 5px;
  opacity: 0.9;
}

.input-group input {
  width: 100%;
  background: transparent;
  border: none;
  border-bottom: 1px solid white;
  padding: 8px 0;
  color: white;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.3s;
}

.input-group input:focus {
  border-bottom-color: white;
}

.input-group input::placeholder {
  color: white;
  opacity: 0.7;
}

/* ปุ่ม Login */
.btn-login {
  width: 100%;
  padding: 12px;
  border-radius: 25px;
  border: none;
  background: white;
  color: #333;
  font-weight: bold;
  font-size: 1rem;
  cursor: pointer;
  margin-top: 0px;
  margin-bottom: 16px;
  transition: transform 0.2s;
}

.btn-login:hover {
  transform: scale(1.02);
}

.signup-text {
  font-size: 0.85rem;
  margin-bottom: 16px;
  margin-top: 0;
}

.signup-text a {
  color: white;
  font-weight: bold;
  text-decoration: none;
}

/* Divider OR */
.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin-bottom: 16px;
  opacity: 0.6;
}
.divider::before,
.divider::after {
  content: "";
  flex: 1;
  border-bottom: 1px solid white;
}
.divider span {
  padding: 0 5px;
  font-size: 1rem;
}

/* Social Buttons */
.btn-social {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 7px;
  margin-top: 0;
  margin-bottom: 16px;
  border-radius: 25px;
  border: none;
  background: white;
  color: #333;
  font-size: 1rem;
  font-weight: 600;
  transition: background 0.2s;
}

.btn-social:hover {
  background: #f0f0f0;
}

/* --- Responsive --- */
@media (max-width: 1024px) {
  .page-container {
    /* ใน Tablet/Laptop เล็ก ลดขอบลงหน่อย */
    padding: 80px 50px;
  }
}

@media (max-width: 768px) {
  .page-container {
    /* ในมือถือ ลดขอบเหลือแค่นิดเดียว ไม่งั้นที่ไ่ม่พอ */
    padding: 40px 20px;
    height: auto;
  }

  .login-card {
    width: 100%;
    max-width: 390px;
    height: auto;
  }

  .content-wrapper {
    flex-direction: column;
    justify-content: center;
    gap: 40px;
  }
}
</style>
