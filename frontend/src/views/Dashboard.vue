<template>
  <div class="page-container">
    <div class="dashboard-card">
      <!-- filter room -->
      <div class="search-room row align-items-center">
        <div class="col-md-6 text-center">
          <img src="@/assets/search_duck.png" alt="Duck" class="duck-image" />
        </div>

        <div class="col-md-6">
          <div
            class="content-wrapper d-flex flex-column justify-content-center align-items-center"
          >
            <h4 class="text-center mb-3 fw-bold">FIND YOUR ROOM</h4>

            <div class="input-group mb-3 custom-search-group">
              <span class="input-group-text bg-white border-end-0">
                <i class="fas fa-search text-muted"></i>
              </span>
              <input
                type="text"
                v-model="searchQuery"
                class="form-control border-start-0 ps-0 shadow-none equal-height"
                placeholder="Search Room..."
              />
              <button
                @click="handleSearch"
                class="btn btn-primary custom-search-btn equal-height"
              >
                Search
              </button>
            </div>

            <div class="row g-2">
              <div class="col-6">
                <div class="dropdown">
                  <button
                    class="form-select custom-input text-start d-flex align-items-center justify-content-between equal-height"
                    type="button"
                    data-bs-toggle="dropdown"
                    data-bs-auto-close="outside"
                    aria-expanded="false"
                    style="cursor: pointer"
                  >
                    <span
                      :class="selectedTypes.length === 0 ? 'text-muted' : ''"
                      class="text-truncate pe-2"
                    >
                      {{
                        selectedTypes.length === 0
                          ? "Type"
                          : selectedTypes.join(", ")
                      }}
                    </span>
                  </button>

                  <ul
                    class="dropdown-menu w-100 border-0 shadow p-2"
                    style="border-radius: 20px"
                  >
                    <li
                      v-for="option in [
                        'Laboratory',
                        'Lecture',
                        'Meeting',
                        'Studio',
                      ]"
                      :key="option"
                    >
                      <div class="dropdown-item rounded">
                        <div class="form-check">
                          <input
                            class="form-check-input"
                            type="checkbox"
                            :value="option"
                            :id="`type-${option}`"
                            v-model="selectedTypes"
                          />
                          <label
                            class="form-check-label w-100"
                            :for="`type-${option}`"
                            style="cursor: pointer"
                          >
                            {{ option }}
                          </label>
                        </div>
                      </div>
                    </li>
                  </ul>
                </div>
              </div>

              <div class="col-6">
                <input
                  type="number"
                  v-model="capacity"
                  placeholder="Capacity"
                  class="form-control custom-input equal-height"
                />
              </div>
            </div>
          </div>
        </div>
      </div>
      <!-- list room -->
      <div class="room-list-container mt-4">
        <div class="row g-3">
          <div class="col-md-6" v-for="room in rooms" :key="room.id">
            <div class="card room-card border-0 shadow-sm">
              <div class="row g-0 h-100">
                <div class="col-7">
                  <div class="img-wrapper h-100">
                    <img :src="room.image" :alt="room.name" class="room-img" />
                  </div>
                </div>

                <div class="col-5">
                  <div
                    class="card-body d-flex flex-column justify-content-center h-100"
                    style="padding-left: 48px"
                  >
                    <h5 class="room-title mb-3">{{ room.name }}</h5>

                    <div class="room-info">
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <i class="fas fa-chalkboard-user icon-width me-2"></i>
                        <span>{{ room.type }}</span>
                      </div>
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <i class="fas fa-user-group icon-width me-2"></i>
                        <span>{{ room.capacity }}</span>
                      </div>
                      <div class="d-flex align-items-center text-secondary">
                        <i class="fas fa-layer-group icon-width me-2"></i>
                        <span>{{ room.floor }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

// 1. Search Query
const searchQuery = ref("");

// 2. Type: กำหนดเป็น "" (String ว่าง) เพื่อให้ตรงกับ value="" ใน option แรก
// ผลลัพธ์: Dropdown จะแสดงคำว่า "Type" เป็นค่าเริ่มต้น
const selectedTypes = ref([]);

// 3. Capacity: กำหนดเป็น "" หรือ null เพื่อให้แสดง Placeholder คำว่า "Capacity"
const capacity = ref("");

// 4. ฟังก์ชันสำหรับปุ่ม Search
const handleSearch = () => {
  // ลอง Log ดูค่าที่เก็บได้
  console.log("-----------------------");
  console.log("Keyword:", searchQuery.value);
  console.log("Type:", selectedTypes.value); // จะได้ค่า 'meeting', 'conference', หรือ ''
  console.log("Capacity:", capacity.value);
  console.log("-----------------------");

  // TODO: ส่งค่าเหล่านี้ไปเรียก API ต่อไป...
};

// Mock Data: สร้างให้เหมือนรูปภาพที่แนบมา
const rooms = ref([
  {
    id: 1,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", // รูปห้องคอม/Lecture
  },
  {
    id: 2,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 3,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1562774053-701939374585?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 4,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1531403009284-440f080d1e12?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 5,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1588072432836-e10032774350?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 6,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1592096304832-62463bfdc822?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
]);
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600&display=swap");

* {
  box-sizing: border-box;
}

.page-container {
  font-family: "Inter", sans-serif;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  /* จัดให้อยู่กลางหน้าจอ */
  display: flex;
  justify-content: center;
  padding-top: 120px;
  padding-left: 110px;
  padding-right: 110px;
}

.search-room {
  /* กำหนดขนาดกล่องหลัก */
  width: 100%;
  max-width: 1069px; /* ไม่ให้กว้างเกินนี้ */
  min-height: 330px;
  background-color: #4c81e7;
  border-radius: 30px;

  /* Reset Padding: ให้ Bootstrap Grid จัดการระยะห่างแทน */
  padding: 16px 145px;
  margin: 0 auto; /* จัดกลาง */
  position: relative;
}

/* ลบ Position Absolute ของรูปออก เพื่อให้มันไหลตาม Grid */
.duck-image {
  max-height: 250px; /* คุมความสูงไม่ให้เป็ดตัวใหญ่เกิน */
  object-fit: contain;
}

/* ปรับ Content Wrapper */
.content-wrapper {
  /* ลบ width/height ที่ตายตัวออก */
  width: 100%;
  color: white;
  /* จัด Layout ภายใน */
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.content-wrapper h1 {
  font-family: "Inter", sans-serif;
  font-size: 32px; /* ปรับให้ใหญ่ขึ้นนิดนึงให้สมดุล */
  font-weight: 700;
  color: white;
}

.input-group {
  width: 360px;
  height: 40px;
  margin-bottom: 16px;
}

.custom-search-group {
  border-radius: 22px;
  overflow: hidden;
}

.custom-search-btn {
  background-color: #f36f45;
  border: none;
  padding-left: 30px;
  padding-right: 30px;
  font-weight: 600;
  cursor: pointer;
}

.custom-search-btn:hover {
  background-color: #e05d35;
}

/* ปรับแต่ง Filter Inputs */
.custom-input {
  border-radius: 50px;
  height: 50px;
  border: none;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  text-align: center;
}

/* Responsive */
@media (max-width: 768px) {
  .search-room {
    padding: 20px;
    text-align: center; /* ในมือถือให้ตัวหนังสือกลาง */
  }

  .content-wrapper h1 {
    font-size: 24px;
  }

  .duck-image {
    max-height: 150px;
    margin-bottom: 20px;
  }
}

/* เพิ่ม class นี้ใน <style> ของคุณ */
.equal-height {
  height: 40px; /* ปรับตัวเลขนี้ตามความสูงที่ต้องการ */
}

/* ปรับให้ icon ใน dropdown อยู่กึ่งกลางแนวตั้งเสมอเมื่อเพิ่มความสูง */
.custom-input {
  display: flex;
  align-items: center;
}

/* --- CSS สำหรับ Room Card --- */

.room-list-container {
  width: 100%;
  max-width: 1069px; /* ให้กว้างเท่ากับกล่อง search ด้านบน */
  margin: 0 auto;
  padding-bottom: 50px;
}

.room-card {
  border-radius: 20px; /* ความโค้งของ Card */
  overflow: hidden; /* บังคับให้รูปไม่ล้นขอบโค้ง */
  transition:
    transform 0.2s,
    box-shadow 0.2s;
  background: white;
  min-height: 180px; /* กำหนดความสูงขั้นต่ำของการ์ด */
}

.room-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1) !important;
}

/* จัดการรูปภาพ */
.img-wrapper {
  overflow: hidden;
  height: 100%;
}

.room-img {
  width: 100%;
  height: 100%;
  object-fit: cover; /* สำคัญ: ทำให้รูปเต็มพื้นที่โดยไม่เสียสัดส่วน */
}

/* จัดการตัวหนังสือ */
.room-title {
  color: #4c81e7; /* สีฟ้าเดียวกับธีม */
  font-weight: 700;
  font-size: 32px;
}

.room-details {
  font-size: 16px;
  color: #888; /* สีเทาตามแบบ */
}

.detail-icon {
  width: 20px; /* กำหนดความกว้าง icon ให้เท่ากัน เพื่อให้ตัวหนังสือตรงกัน */
  text-align: center;
  color: #888;
}

/* Responsive */
@media (max-width: 768px) {
  .room-card {
    min-height: auto; /* มือถือให้สูงตามเนื้อหา */
  }
  .room-title {
    font-size: 20px;
    margin-top: 10px;
  }
}
</style>
