<template>
	<div class="page-container">
    <div class="status-summary-cards">
      <div class="card-wrapper card-item">
        <img src="../assets/total_reservation.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-total-reservation">{{ stats.total }}</h2>
        </div>
      </div>
      <div class="card-wrapper card-item">
        <img src="../assets/pending.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-pending">{{ stats.pending }}</h2>
        </div>
      </div>
			<div class="card-wrapper card-item">
        <img src="../assets/approved.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-approved">{{ stats.approved }}</h2>
        </div>
      </div>
			<div class="card-wrapper card-item">
        <img src="../assets/rejected.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-rejected">{{ stats.rejected }}</h2>
        </div>
      </div>
    </div>
		
		<div class="recent-header">
      <h1 class="recent">Recent Reservation</h1>
      <div class="filter-group">
        <select v-model="selectedRoomType" class="filter-dropdown">
          <option value="all">All Room Types</option>
          <option value="Lab Room">Lab Room</option>
          <option value="Lecture Room">Lecture Room</option>
          <option value="Studio">Studio</option>
          <option value="Meeting Room">Meeting Room</option>
        </select>
      </div>
    </div>

		<div class="reservation-list">
      <div v-for="item in paginatedData" :key="item.id" class="reservation-row">
        <div class="col-icon">
          <div :class="['icon-bg', item.roomType.toLowerCase().replace(' ', '-')]">
             <img :src="getRoomIcon(item.roomType)" alt="room icon" />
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
          <div class="date">{{ item.username }}</div>
          <div class="time">{{ item.email }}</div>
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
      <button @click="currentPage--" :disabled="currentPage === 1">Prev</button>
      <span>Page {{ currentPage }}</span>
      <button @click="currentPage++" :disabled="currentPage * 5 >= filteredReservations.length">Next</button>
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

// Mockup Data (ข้อมูลสมมติ)
const allReservations = ref([
  { id: 1, subject: '204212 Modern-App', roomName: 'CSB301', roomType: 'Lab Room', floor: '3rd floor', date: 'Jan 03, 2026', time: '11:00 - 17:00', username: 'Nun', email: 'Nun@gmail.com', status: 'Pending' },
  { id: 2, subject: '204212 Modern-App', roomName: 'CSB201', roomType: 'Lecture Room', floor: '2nd floor', date: 'Jan 04, 2026', time: '09:00 - 12:00', username: 'Tan', email: 'Tan@gmail.com', status: 'Approve' },
  { id: 3, subject: 'Senior Project Meeting', roomName: 'CSB102', roomType: 'Meeting Room', floor: '1st floor', date: 'Jan 05, 2026', time: '13:00 - 15:00', username: 'Nine', email: 'Nine@gmail.com', status: 'Rejected' },
  // ... เพิ่มข้อมูลให้มากกว่า 5 รายการเพื่อทดสอบ Next Page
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

// ฟังก์ชันดึงไอคอนตามประเภทห้อง
const getRoomIcon = (type) => {
  // ใส่ path ของรูปไอคอนตามประเภท
  const icons = {
    'Lab Room': new URL('../assets/monitor-icon.png', import.meta.url).href,
    'Lecture Room': new URL('../assets/lecture-icon.png', import.meta.url).href,
    // ... อื่นๆ
  };
  return icons[type] || icons['Lab Room'];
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
  padding-top: 120px;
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
}






.recent-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 40px;
  margin-bottom: 20px;
}

.filter-dropdown {
  padding: 8px 15px;
  border-radius: 8px;
  border: 1px solid #ddd;
  background-color: white;
  color: #4C67EB;
  font-weight: 600;
  cursor: pointer;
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
.col-title { flex: 2; }
.col-datetime { flex: 1.5; }
.col-username { flex: 1.5 }
.col-status { flex: 1; text-align: center; }
.col-actions { flex: 1.5; display: flex; gap: 10px; justify-content: flex-end; }

.icon-bg {
  width: 45px;
  height: 45px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.icon-bg.lab-room { background-color: #FFF3D6; } /* สีเหลืองอ่อน */
.icon-bg.lecture-room { background-color: #D6FFE4; } /* สีเขียวอ่อน */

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
.status-tag.pending { background: #fff0c4; color: #c9940f; }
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
.btn-edit { background: #D6E0FF; color: #4C67EB; }
.btn-cancel { background: #FFD6D6; color: #C40000; border: 1px solid #FFADAD; }
.btn-detail { background: #EEEEEE; color: #666; }

.pagination {
  margin-top: 30px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  padding-bottom: 50px;
}

</style>
