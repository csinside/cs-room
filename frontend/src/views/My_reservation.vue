<template>
	<div class="page-container">
    <div class="status-summary-cards">
      <div class="card-wrapper card-item" @click="setFilter('all')">
        <img src="../assets/total_reservation.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-total-reservation">{{ stats.total }}</h2>
        </div>
      </div>
      <div class="card-wrapper card-item" @click="setFilter('Pending')">
        <img src="../assets/pending.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-pending">{{ stats.pending }}</h2>
        </div>
      </div>
			<div class="card-wrapper card-item" @click="setFilter('Approve')">
        <img src="../assets/approved.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-approved">{{ stats.approved }}</h2>
        </div>
      </div>
			<div class="card-wrapper card-item" @click="setFilter('Rejected')">
        <img src="../assets/rejected.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-rejected">{{ stats.rejected }}</h2>
        </div>
      </div>
    </div>
		
		<div class="recent-header">
      <h2 class="recent">Recent Reservation</h2>
      <div class="dropdown">
        <button 
          class="btn bg-white border d-flex align-items-center gap-2 shadow-sm" 
          type="button" 
          data-bs-toggle="dropdown" 
          aria-expanded="false"
          data-bs-offset="[0, 10]"
          style="border-radius: 10px; padding: 10px 20px; color: #4C67EB; font-weight: 600;"
        >
          {{ roomTypeLabels[selectedRoomType] }}
          <i class="fas fa-chevron-down ms-2" style="font-size: 0.8em;"></i>
        </button>

        <ul class="dropdown-menu shadow-lg border-0 rounded-4 p-2 animate-slide">
          <li v-for="(label, key) in roomTypeLabels" :key="key">
            <a class="dropdown-item rounded px-3 py-2" :class="{ 'active-item': selectedRoomType === key }" :style="{ color: selectedRoomType === key ? '' : '#888888' }" href="#" @click.prevent="selectedRoomType = key">
              {{ label }}
            </a>
          </li>
        </ul>
      </div>
    </div>

		<div class="reservation-list">
      <div v-for="item in paginatedData" :key="item.id" class="reservation-row">
        <div class="col-icon">
          <div :class="['icon-bg', item.status.toLowerCase()]">
             <img :src="getRoomIcon(item.roomType, item.status)" alt="room icon" class="room-icon-img" />
          </div>
        </div>

        <div class="col-title">
          <div class="title-main">{{ item.subject }}</div>
          <div class="sub-detail">{{ item.roomName }} • {{ item.roomType }} • {{ item.floor }}</div>
        </div>

        <div class="col-datetime">
          <div class="date">{{ item.date }}</div>
          <div class="time">{{ item.time }}</div>
        </div>

				<div class="col-username">
          <div class="date">{{ item.email }}</div>
        </div>

        <div class="col-status">
          <span :class="['status-tag', item.status.toLowerCase()]">
            ● {{ item.status }}
          </span>
        </div>

        <div class="col-actions">
          <template v-if="item.status === 'Pending'">
            <button class="btn btn-edit">Edit</button>
            <button class="btn btn-cancel">Cancel</button>
          </template>
          <template v-else-if="item.status === 'Approve'">
            <button class="btn btn-cancel">Cancel</button>
          </template>
          <template v-else-if="item.status === 'Rejected'">
            <button class="btn btn-detail">Detail</button>
          </template>
        </div>
      </div>
    </div>

    <div class="pagination">
      <button @click="currentPage--" :disabled="currentPage === 1" class="page-nav">&lt;</button>
      <div class="page-numbers">
        <button 
          v-for="page in displayedPages" 
          :key="page" 
          @click="page !== '...' ? currentPage = page : null"
          :class="['page-btn', { active: currentPage === page, disabled: page === '...' }]">{{ page }}</button>
      </div>
      <button @click="currentPage++" :disabled="currentPage >= totalPages" class="page-nav">&gt;</button>
    </div>

  </div>
</template>

<!-- <script setup>
	import { ref } from 'vue';
	const stats = ref({
		total: 20,
		pending: 21,
		approved: 22,
		rejected: 23
	});
</script> -->

<script setup>
import { ref, computed } from 'vue';

// ข้อมูลสรุป
const stats = ref({ total: 20, pending: 5, approved: 12, rejected: 3 });

// สถานะการฟิลเตอร์
const currentFilter = ref('all'); // กรองตามการ์ด (Status)
const selectedRoomType = ref('all'); // กรองตาม Dropdown
const currentPage = ref(1);

const roomTypeLabels = {
  'all': 'All Room Types',
  'Laboratory': 'Laboratory',
  'Lecture': 'Lecture',
  'Studio': 'Studio',
  'Meeting': 'Meeting'
};

const setFilter = (status) => {
  currentFilter.value = status;
  currentPage.value = 1;
};

// Mockup Data (ข้อมูลสมมติ)
const allReservations = ref([
  { id: 1, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: ' 03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 2, subject: '204212 Modern-App', roomName: 'CSB201', roomType: 'Lecture', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 3, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 4, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 5, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 6, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 7, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 8, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 9, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 10, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 11, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: ' 03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 12, subject: '204212 Modern-App', roomName: 'CSB201', roomType: 'Lecture', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 13, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 14, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 15, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 16, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 17, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 18, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 19, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 20, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 11, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: ' 03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 12, subject: '204212 Modern-App', roomName: 'CSB201', roomType: 'Lecture', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 13, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 14, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 15, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 16, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 17, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  { id: 18, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Laboratory', floor: '3rd floor', date: '03 Jan 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 19, subject: '204212 Modern-App', roomName: 'CSB202', roomType: 'Studio', floor: '2nd floor', date: '04 Jan 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 20, subject: 'Senior Project Meeting', roomName: 'CSB202', roomType: 'Studio', floor: '1st floor', date: '05 Jan 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  
]);

// Logic การฟิลเตอร์ข้อมูล
const filteredReservations = computed(() => {
  return allReservations.value.filter(item => {
    const statusMatch = currentFilter.value === 'all' || item.status === currentFilter.value;
    const typeMatch = selectedRoomType.value === 'all' || item.roomType === selectedRoomType.value;
    return statusMatch && typeMatch;
  });
});

// Logic แบ่งหน้า (Pageละ 5 แถว)
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * 5;
  const end = start + 5;
  return filteredReservations.value.slice(start, end);
});

const totalPages = computed(() => Math.ceil(filteredReservations.value.length / 5));

const displayedPages = computed(() => {
  const total = totalPages.value;
  const current = currentPage.value;
  
  if (total <= 7) {
    return Array.from({ length: total }, (_, i) => i + 1);
  }

  const pages = [];
  pages.push(1);

  if (current > 4) {
    pages.push('...');
  } else {
    for (let i = 2; i < Math.max(2, current - 1); i++) {
      pages.push(i);
    }
  }

  const start = Math.max(2, current - 1);
  const end = Math.min(total - 1, current + 1);

  for (let i = start; i <= end; i++) {
    pages.push(i);
  }

  if (total - current > 3) {
    pages.push('...');
  } else {
    for (let i = end + 1; i < total; i++) {
      pages.push(i);
    }
  }

  if (total > 1) {
    pages.push(total);
  }

  return pages;
});

// ฟังก์ชันดึงไอคอนตามประเภทห้อง
const getRoomIcon = (type, status) => {
  let color = 'blue';
  const s = status.toLowerCase();
  if (s === 'pending') color = 'yellow';
  else if (s === 'approve') color = 'green';
  else if (s === 'rejected') color = 'red';

  return new URL(`../assets/${type}-${color}.png`, import.meta.url).href;
};
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.page-container {
  position: relative;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-top: 65px;
  padding-left: 110px;
  padding-right: 110px;
}

.status-summary-cards {
  width: 100%; 
  max-width: 1069px; 
  display: flex;        
  flex-wrap: wrap;      
  justify-content: center; 
  align-items: center;    
  gap: 20px;             
  margin: 0 auto;
	overflow: visible;      
  padding-top: 20px;
	padding-bottom: 20px;
}

.size-cards {
  
  width: 100%;
  max-width: 250px;      
  height: auto;          
  object-fit: contain;
}

.card-wrapper {
  position: relative; 
  display: inline-block;
  overflow: visible; 
}

.card-text {
  position: absolute; 
  top: 65px;         
  left: 37px;         
  color: #ffffff;     
  pointer-events: none; 
}

.number-total-reservation {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #0F2E72; 
}

.number-pending {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #672500; 
}

.number-approved {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #003F2D; 
}

.number-rejected {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #77002A; 
}

.card-item {
  cursor: pointer;
  transition: transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.card-item:hover {
  transform: translateY(-10px) scale(1.05);
  z-index: 50;
}

.recent {
	color: #4C67EB;
  font-weight: bold;
}

.recent-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 40px;
  margin-bottom: 20px;
}

.animate-slide {
  animation: slideIn 0.2s ease forwards;
}

@keyframes slideIn {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

.active-item {
  background-color: #f0f4ff;
  color: #4C67EB;
  font-weight: 600;
}

.dropdown-item:hover {
  background-color: #efeff18b;
  color: #888888 !important;
}

.reservation-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.reservation-row {
  display: flex;
  align-items: center;
  background-color: white;
  padding: 15px 25px;
  border-radius: 15px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.03);
  transition: transform 0.2s;
}

/* จัดสัดส่วน Column */
.col-icon { flex: 0.5; }
.col-title { flex: 1.5; }
.col-datetime { flex: 1.5; display: flex; flex-direction: column; align-items: center; }
.col-username { flex: 1.5; text-align: center; }
.col-status { flex: 1.5; text-align: center; }
.col-actions { flex: 1.5; display: flex; gap: 10px; justify-content: flex-end; }

.icon-bg {
  width: 50px;
  height: 50px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.icon-bg.pending { background-color: #FFF0C4; } 
.icon-bg.approve { background-color: #D6FFE4; }
.icon-bg.rejected { background-color: #FFD6D6; }

.room-icon-img {
  width: 30px;
  height: 30px;
  object-fit: contain;
}

.title-main { font-weight: 600; font-size: 16px; color: #333; }
.sub-detail { font-size: 13px; color: #999; margin-top: 4px; }

.date { font-weight: 500; color: #444; }
.time { font-size: 13px; color: #AAA; }

/* Status Tags */
.status-tag {
  padding: 5px 15px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}
.status-tag.pending { background: #FFF0C4; color: #c9940f; }
.status-tag.approve { background: #D6FFE4; color: #008A3E; }
.status-tag.rejected { background: #FFD6D6; color: #C40000; }

/* Buttons */
.btn {
  padding: 6px 15px;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  font-size: 13px;
  transition: opacity 0.2s;
}

.btn-edit,
.btn-cancel,
.btn-detail {
  width: 60px;
  padding: 6px 0;
  transition: all 0.2s ease;
}

.btn-edit:hover,
.btn-cancel:hover,
.btn-detail:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  font-weight: 600;
}

.btn-edit { background: #D6E0FF; color: #4C67EB; }
.btn-cancel { background: #FFD6D6; color: #C40000; }
.btn-detail { background: #EEEEEE; color: #666; }

.pagination {
  margin-top: 30px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  padding-bottom: 50px;
}

.page-nav {
  background: none;
  border: none;
  font-size: 20px;
  color: #666;
  cursor: pointer;
  padding: 0 10px;
}

.page-nav:disabled {
  color: #ccc;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  gap: 5px;
}

.page-btn {
  background: none;
  border: none;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #666;
  font-weight: 500;
  transition: all 0.2s;
}

.page-btn.active {
  background-color: #4C67EB;
  color: white;
}

.page-btn:hover:not(.active):not(.disabled) {
  background-color: #e0e7ff;
  color: #4C67EB;
}

.page-btn.disabled {
  cursor: default;
}

</style>
