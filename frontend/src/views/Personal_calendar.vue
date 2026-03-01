<template>
  <LoadingScreen :isLoading="isLoading" message="Loading Calendar..." speed="0.001s"/>
  <div
    v-if="googleCalendarUrl"
    class="w-100 h-100 bg-white rounded-4 shadow-sm overflow-hidden"
    style="border: 1px solid #ececec"
  >
    <iframe
      :src="googleCalendarUrl"
      style="border: 0; width: 100%; height: 100%; min-height: 800px"
      frameborder="0"
      scrolling="no"
    >
    </iframe>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import api from "@/services/api";
import LoadingScreen from "@/components/Loading_screen.vue";
const isLoading = ref(true);

const googleCalendarId = ref('');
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
const fetchCalendarId = async () => {
    try {
        const response = await api.get('users/get_calendar_id');
        googleCalendarId.value = response.data;
    } catch (error) {
        console.error("Failed to fetch Master Calendar ID:", error);
    }
}

const fetchSyncCalendar = async () => {
    try {
        await api.post('/user_calendar/sync_data');
    } catch (error) {
        console.error("Failed to sync data with calendar:", error);
    }
}

onMounted( async () => {
    await fetchCalendarId();
    await fetchSyncCalendar();
    isLoading.value=false;
});
</script>