// src/main.js
import { createApp } from 'vue'
import VCalendar from 'v-calendar';
import router from './router'

// Styles
import "./css/main.css" // อย่าลืม main.css ของคุณ
import 'v-calendar/style.css';
import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap/dist/js/bootstrap.bundle.min.js"; 

import App from './App.vue' // ใช้ตัวนี้ตัวเดียวพอ

const app = createApp(App);
app.use(VCalendar, {})
app.use(router);
app.mount("#app")