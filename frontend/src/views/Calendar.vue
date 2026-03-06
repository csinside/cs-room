<template>
  <LoadingScreen :isLoading="isLoading" message="Loading Calendar..." speed="4s"/>
  
  <div class="calendar-illustration-page">
    
    <div class="calendar-card">
      
      <div class="rings-container">
        <div class="ring-item" v-for="n in 6" :key="n">
          <div class="metal-ring"></div>
          <div class="paper-hole"></div>
        </div>
      </div>

      <div class="card-header-red">
        <h1 class="calendar-title">{{ title }}</h1>
      </div>

      <div class="card-body-white">
        
        <div class="action-row">
          <button class="cal-button" @click="toggleView">
            <img src="@/assets/google-cal.svg" alt="google-calendar" class="duck-img">
            <span>{{ buttonText }}</span>
          </button>
        </div>

        <div class="iframe-container">
          <iframe
            v-if="googleCalendarUrl"
            :src="googleCalendarUrl"
            @load="onIframeLoad"
            frameborder="0"
            scrolling="no"
          >
          </iframe>
        </div>
        
        <div class="page-fold"></div>
      </div>
      
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import api from "@/services/api";
import LoadingScreen from "@/components/Loading_screen.vue";

const viewMode = ref('department'); // 'department' or 'personal'
const isLoading = ref(true);
const googleCalendarId = ref("");

const title = computed(() => viewMode.value === 'department' ? "DEPARTMENT'S CALENDAR" : "MY CALENDAR");
const buttonText = computed(() => viewMode.value === 'department' ? 'My Calendar' : 'Department Calendar');


const googleCalendarUrl = computed(() => {
  if (!googleCalendarId.value) return "";

  const encodedId = encodeURIComponent(googleCalendarId.value);
  const targetDate = new Date();
  targetDate.setDate(targetDate.getDate() + 3);

  const year = targetDate.getFullYear();
  const month = String(targetDate.getMonth() + 1).padStart(2, "0");
  const day = String(targetDate.getDate()).padStart(2, "0");

  const formattedDate = `${year}${month}${day}/${year}${month}${day}`;

  return `https://calendar.google.com/calendar/embed?src=${encodedId}&mode=WEEK&dates=${formattedDate}&ctz=Asia/Bangkok&showTitle=0&showNav=1&showDate=1&showPrint=0&showTabs=1&showCalendars=0&showTz=0&bgcolor=%23ffffff`;
});

const fetchMasterCalendarId = async () => {
  try {
    const response = await api.get("/master_calendar/id");
    googleCalendarId.value = response.data;
  } catch (error) {
    console.error("Failed to fetch Master Calendar ID:", error);
    isLoading.value = false;
  }
};

const fetchPersonalCalendarId = async () => {
    try {
        const response = await api.get('users/get_calendar_id');
        googleCalendarId.value = response.data;
    } catch (error) {
        console.error("Failed to fetch Personal Calendar ID:", error);
        isLoading.value = false;
    }
}

const fetchSyncCalendar = async () => {
    try {
        await api.post('/user_calendar/sync_data');
    } catch (error) {
        console.error("Failed to sync data with personal calendar:", error);
    }
}

const toggleView = () => {
  viewMode.value = viewMode.value === 'department' ? 'personal' : 'department';
};

const onIframeLoad = () => {
  isLoading.value = false;
};

watch(viewMode, async (newMode) => {
  isLoading.value = true;
  googleCalendarId.value = ''; // Clear old ID to hide iframe while loading new one
  if (newMode === 'department') {
    await fetchMasterCalendarId();
  } else { // 'personal'
    await fetchPersonalCalendarId();
    await fetchSyncCalendar();
  }
  if (!googleCalendarId.value) isLoading.value = false;
}, { immediate: true });
</script>

<style scoped>
/* พื้นหลังสีฟ้าสดใสแบบในรูป */
.calendar-illustration-page {
  /* background-color: #4dc2f8;  */
  min-height: 100vh;
  padding: 40px 20px 60px 20px;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* ตัวกล่องปฏิทิน */
.calendar-card {
  width: 100%;
  max-width: 1400px;
  position: relative;
  /* เงาแบบ Flat Design (เงาทึบตกลงมาตรงๆ) */
  box-shadow: 15px 15px 0px rgba(0, 0, 0, 0.1);
  border-radius: 24px;
  margin-top: 30px; /* เว้นที่ให้ห่วงเหล็ก */
}

/* ส่วนขดลวดและรูเจาะ */
.rings-container {
  position: absolute;
  top: -35px;
  left: 0;
  width: 100%;
  display: flex;
  justify-content: space-evenly;
  padding: 0 40px;
  z-index: 10;
  pointer-events: none;
}

.ring-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* ตัวเหล็ก */
.metal-ring {
  width: 14px;
  height: 55px;
  background: linear-gradient(90deg, #9e9e9e 0%, #d4d4d4 50%, #757575 100%);
  background: linear-gradient(90deg, #d4d4d4 100%);
  border-radius: 8px;
  box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
  z-index: 2;
}

/* รูเจาะกระดาษบนสีแดง */
.paper-hole {
  width: 22px;
  height: 22px;
  background-color: #2c2c2c;
  border-radius: 50%;
  position: absolute;
  top: 40px; /* ให้อยู่ตรงกับแถบสีแดงพอดี */
  box-shadow: inset 0 3px 6px rgba(0,0,0,0.6);
  z-index: 1;
}

/* ส่วนหัวสีแดง */
.card-header-red {
  background-color: #e14343;
  padding: 50px 20px 30px;
  border-radius: 24px 24px 0 0;
  text-align: center;
  position: relative;
  z-index: 5;
}

.calendar-title {
  color: white;
  margin: 0;
  font-size: 2.5rem;
  font-weight: 800;
  letter-spacing: 1px;
  /* เงาตัวหนังสือให้ดูนูนขึ้นมานิดนึง */
  text-shadow: 2px 2px 0px rgba(0,0,0,0.15); 
}

/* ส่วนเนื้อหาสีขาว */
.card-body-white {
  background-color: #ffffff;
  padding: 23px 40px;
  border-radius: 0 0 24px 24px;
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* แถบปุ่มกด */
.action-row {
  display: flex;
  justify-content: flex-end;
}

/* ปุ่ม My Calendar รูปเป็ด */
.cal-button {
  display: flex;
  align-items: center;
  gap: 8px;
  background-color: #ffffff;
  border: 1px solid #e2e8f0;
  padding: 6px 16px 6px 6px;
  border-radius: 20px;
  cursor: pointer;
  font-size: 17px;
  font-weight: 600;
  color: #4c81e7;
  transition: all 0.2s ease;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.cal-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
  border-color: #4c81e7;
  color: #4c81e7;
}

.duck-img {
  width: 28px;
  height: 28px;
  object-fit: cover;
}

/* กรอบ Iframe */
.iframe-container {
  border-radius: 12px;
  overflow: hidden;
  border: 2px solid #f0f0f0;
  background-color: #fafafa;
  position: relative;
  z-index: 2;
}

.iframe-container iframe {
  width: 100%;
  min-height: 700px;
  display: block;
}

/* ลูกเล่นกระดาษพับที่มุมขวาล่าง (แบบในรูปอ้างอิง) */
.page-fold {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, transparent 50%, #e0e0e0 50%);
  border-bottom-right-radius: 24px;
  box-shadow: -4px -4px 10px rgba(0,0,0,0.05);
  z-index: 3;
}

@media (max-width: 768px) {
  .calendar-illustration-page {
    padding: 60px 10px 40px;
  }
  .card-body-white {
    padding: 20px;
  }
  .calendar-title {
    font-size: 1.8rem;
  }
  .rings-container {
    padding: 0 10px;
  }
}
</style>