<script setup>
import { ref } from 'vue';
import requestList from '@/moc-data/request_list.json';

const rooms = ref(requestList);
</script>

<template>
  <div class="container mt-4">
    <h3>รายชื่อห้องพัก</h3>
    <ul class="list-group">
      <li v-for="room in rooms" :key="room.id">
        {{ room.title }}
        <span class="badge bg-primary">{{ room.room_name }}</span>
      </li>
    </ul>
    
    <p v-if="rooms.length === 0">ไม่พบข้อมูล</p>
  </div>
</template>