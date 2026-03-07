<script setup>
import { ref, reactive, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useAuth } from "@/services/useAuth";
import api from "@/services/api";
import Cookies from "js-cookie";
import Iridescence from "@/components/Iridescence.vue";
import eyeOpen from "@/assets/eye-open.png";
import eyeClose from "@/assets/eye-close.png";

const router = useRouter();
const route = useRoute();
const loading = ref(false);
const error_message = ref("");
const { fetchProfile } = useAuth();

// ใช้ reactive object ตามต้นแบบ logic
const form_data = reactive({
  email: "",
  password: "",
});

const errors = ref({});

const showPassword = ref(false);
const togglePassword = () => {
  showPassword.value = !showPassword.value;
};

const validateForm = () => {
  errors.value = {};

  // ตรวจสอบ Email
  if (!form_data.email.trim()) {
    errors.value.email = "* Required"; // เปลี่ยนข้อความให้เหมือน Create Room
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form_data.email)) {
    errors.value.email = "* Invalid email format";
  }

  // ตรวจสอบ Password
  if (!form_data.password) {
    errors.value.password = "* Required"; // เปลี่ยนข้อความให้เหมือน Create Room
  }

  return Object.keys(errors.value).length === 0;
};

// ฟังก์ชัน Sign In ที่มี Logic การเชื่อมต่อ API
const handle_signin = async () => {
  loading.value = true;
  error_message.value = "";

  try {
    // เตรียมข้อมูลแบบ x-www-form-urlencoded ตามโค้ดต้นฉบับ
    //const params = new URLSearchParams();
    //params.append("email", form_data.email);
    //params.append("password", form_data.password);

    const response = await api.post(
      "/signin",
      {
        email: form_data.email,
        password: form_data.password,
      },
      {
        headers: { "Content-Type": "application/json" },
      },
    );

    // เก็บ Token และ Redirect
    const token = response.data.access_token;
    //localStorage.setItem("user_token", token);

    const isHttps = window.location.protocol === 'https:';
    Cookies.set("user_token", token, { expires: 7, secure: isHttps, sameSite: 'strict' });

    await fetchProfile();
    //await router.push("/dashboard"); // it didn't cathc up with fetchProfile
    window.location.href = "/dashboard"; // force to go to this url
  } catch (error) {
    console.error("Sign In Error:", error.response?.data);
    error_message.value = error.response?.data?.detail || "Invalid credentials";
  } finally {
    loading.value = false;
  }
};

const sign_in_with_google = () => {
  console.log("Sign in with Google");
  window.location.href = `${api.defaults.baseURL}/google/login`;
};

const sign_in_with_github = () => {
  console.log("Sign in with GitHub");
  window.location.href = `${api.defaults.baseURL}/github/login`;
};

// SSO Token from url & backward prevent
onMounted(async () => {
  //fetchProfile();
  // prevent already login
  //if (localStorage.getItem("user_token")) {
  if (Cookies.get("user_token")) {
    router.push("/dashboard");
    return;
  }

  // If the URL looks like: /login?token=eyJhbG...
  const urlToken = route.query.token;

  if (urlToken) {
    // Perform the exact same steps as handleLogin success
    //localStorage.setItem("user_token", urlToken);

    const isHttps = window.location.protocol === 'https:';
    Cookies.set("user_token", urlToken, { expires: 7, secure: isHttps, sameSite: 'strict' });
    await fetchProfile();

    // Optional: Clean the URL so the token doesn't linger
    window.history.replaceState({}, document.title, window.location.pathname);
    window.location.href = "/dashboard"; // force to go to this url
  }
});

// สมมติว่านี่คือฟังก์ชันตอนกดปุ่ม Login
const loginAsAdmin = () => {
  localStorage.setItem("userRole", "admin"); // เก็บค่า 'admin' ลงใน browser
  router.push("/dashboard");
};

const loginAsTeacher = () => {
  localStorage.setItem("userRole", "teacher");
  router.push("/dashboard");
};
</script>

<template>
  <div class="page-container">
    <div class="iridescence-background">
      <Iridescence
        :color="[0, 0.6, 0.8]"
        :speed="0.7"
        :amplitude="0.1"
        :mouseReact="false"
      />
    </div>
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

      <div class="signin-card">
        <h3 class="card-title">Sign In</h3>
        <p class="card-subtitle">Sign in to manage your reservations</p>

        <div v-if="error_message" class="error-message">
          {{ error_message }}
        </div>

        <form @submit.prevent="handle_signin" class="signin-form">
          <div class="input-group">
            <input
              type="email"
              v-model="form_data.email"
              placeholder="Email"
              :class="{ 'input-error': errors.email }"
              @input="errors.email = ''"
            />
            <span v-if="errors.email" class="field-error">{{
              errors.email
            }}</span>
          </div>

          <div class="input-group password-group">
            <input
              :type="showPassword ? 'text' : 'password'"
              v-model="form_data.password"
              placeholder="Password"
              :class="{ 'input-error': errors.password }"
              @input="errors.password = ''"
            />
            <button
              type="button"
              class="toggle-password-btn"
              @click="togglePassword"
            >
              <img
                :src="showPassword ? eyeClose : eyeOpen"
                alt="toggle password"
                style="width: 20px; height: 20px"
              />
            </button>
            <span v-if="errors.password" class="field-error">{{
              errors.password
            }}</span>
          </div>

          <button type="submit" class="btn-signin btn-text" :disabled="loading">
            {{ loading ? "Signing in..." : "Sign In" }}
          </button>

          <p class="signup-text">
            Don't have an account? <a href="/signup">Sign Up</a>
          </p>

          <div class="divider">
            <span>OR</span>
          </div>

          <button
            type="button"
            class="btn-social btn-text"
            @click="sign_in_with_google"
          >
            <img src="@/assets/google_logo.png" alt="Google" width="20" />
            Sign in with Google
          </button>

          <button
            type="button"
            class="btn-social btn-text"
            @click="sign_in_with_github"
          >
            <img src="@/assets/GitHub_logo.png" alt="GitHub" width="20" />
            Sign in with GitHub
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<style>
#app {
  font-family: "Inter", sans-serif !important;
  padding: 0 !important;
}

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
  min-height: calc(100vh - 70px);

  background: url("@/assets/bg-image.png");
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;

  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 150px;
  /* overflow-y: auto; */
  overflow: hidden;

  font-family: "Inter", sans-serif;
}

.iridescence-background {
  position: absolute;
  width: 100%;
  height: 100%;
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
  padding-top: 0;
  gap: 15px;
}

.cs-text {
  font-family: "Anton", sans-serif;
  font-size: 15rem;
  color: #ffef77;
  margin: 0;
  line-height: 1;
  text-shadow: 2px 2px 10px rgba(0, 0, 0, 0.1);
  letter-spacing: 7px;
  padding-top: 0;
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

.signin-card {
  width: 390px;
  min-height: 478px;

  display: flex;
  flex-direction: column;
  justify-content: center;

  padding: 38px;
  border-radius: 40px;

  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(30px);
  border: 2px solid #ffffff;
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
  font-weight: 500;
}

/* --- Error Message Style --- */
.error-message {
  color: #ff6b6b; /* สีแดงสว่าง */
  background: rgba(255, 255, 255, 0.9);
  padding: 8px;
  border-radius: 8px;
  margin-bottom: 15px;
  font-size: 0.9rem;
  font-weight: 600;
  text-align: center;
  border: 1px solid #ff6b6b;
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
  box-shadow: none !important;
}

.input-group input:focus,
.input-group input:active {
  outline: none;
  box-shadow: none !important;
  border-bottom-color: #ffef77bf; /* เปลี่ยนสีเส้นตอน Focus ให้เข้ากับ Theme */
}

.input-group input::placeholder {
  color: white;
  font-weight: 500;
  opacity: 0.7;
}

/* 2. แก้ปัญหาพื้นหลังสีฟ้า/เหลือง และสีฟอนต์เพี้ยน เวลากด Auto-fill ของเบราว์เซอร์ */
.input-group input:-webkit-autofill,
.input-group input:-webkit-autofill:hover,
.input-group input:-webkit-autofill:focus,
.input-group input:-webkit-autofill:active {
  /* ใช้วิธีเปลี่ยนสีพื้นหลังให้โปร่งใส โดยดึงสีผ่าน box-shadow คลุมเข้าไปข้างใน */
  -webkit-box-shadow: 0 0 0 30px transparent inset !important;

  /* บังคับสีฟอนต์ให้เป็นสีขาว (เนื่องจากปกติ autofill จะเปลี่ยนเป็นสีดำ) */
  -webkit-text-fill-color: white !important;

  /* หน่วงเวลาการเปลี่ยนสี background ให้นานมากๆ จนมองไม่เห็น (Trick ของ CSS) */
  transition: background-color 5000s ease-in-out 0s;

  /* ถนอมเส้นขอบล่างเอาไว้ */
  border-bottom: 1px solid white;
}

/* ปุ่ม Login */
.btn-text {
  font-size: 1rem;
  font-weight: 600;
  font-family: "Inter", sans-serif;
  color: #3a87d4;
}

.btn-signin {
  width: 100%;
  justify-content: center;
  padding: 7px 0px;
  margin-top: 0;
  margin-bottom: 16px;
  border-radius: 10px;
  border: none;
  background: white;
  transition: background 0.2s;
}

.btn-signin:hover:not(:disabled) {
  cursor: pointer;
  transform: scale(1.02);
  background: #f0f0f0;
}

/* ปุ่มตอน Loading */
.btn-signin:disabled {
  background: rgba(255, 255, 255, 0.6);
  cursor: not-allowed;
  transform: none;
}

.signup-text {
  font-size: 1rem;
  margin-bottom: 16px;
  margin-top: 0;
  font-weight: 500;
}

.signup-text a {
  color: white;
  font-weight: bold;
  text-decoration: none;
}
.signup-text a:hover {
  text-decoration: underline;
}

/* Divider OR */
.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin-bottom: 16px;
  /* opacity: 0.6; */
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
  font-weight: 500;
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
  border-radius: 10px;
  border: none;
  background: white;
  transition: background 0.2s;
}

.btn-social:hover {
  cursor: pointer;
  transform: scale(1.02);
  background: #f0f0f0;
}

/* --- ส่วนปุ่มดูรหัสผ่าน --- */
.password-group {
  position: relative; /* เพื่อให้ปุ่มตาลอยอยู่ข้างในกล่องนี้ได้ */
}

.password-group input {
  padding-right: 35px; /* เว้นที่ว่างด้านขวา กันข้อความทับรูปตา */
}

.toggle-password-btn {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%); /* จัดให้อยู่กึ่งกลางแนวตั้งพอดี */
  background: none;
  border: none;
  color: white;
  opacity: 0.7;
  cursor: pointer;
  padding: 5px;
  font-size: 1rem;
  transition: opacity 0.2s;
}

.toggle-password-btn:hover {
  opacity: 1;
}

.toggle-password-btn:focus {
  outline: none;
}

/* --- Responsive --- */
@media (max-width: 1024px) {
  .page-container {
    padding: 80px 50px;
  }
}

@media (max-width: 768px) {
  .page-container {
    padding: 40px 20px;
    height: auto;
    overflow-y: auto;
  }

  .signin-card {
    width: 100%;
    max-width: 390px;
    height: auto;
    min-height: auto;
  }

  .content-wrapper {
    flex-direction: column;
    justify-content: center;
    gap: 40px;
  }
}

.field-error {
  color: #ffef77; /* ใช้สีเหลือง/แดงให้เข้ากับตีมมืดของคุณ */
  font-size: 0.8rem;
  margin-top: 5px;
  display: block;
  font-weight: 500;
}

.input-error {
  border-bottom-color: #ffef77 !important; /* เปลี่ยนเส้นขอบล่างให้เตือนสายตา */
}
</style>
