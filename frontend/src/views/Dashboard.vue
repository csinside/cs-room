<template>
  <div class="page-container">
    <div class="dashboard-card">
      <div class="search-room row align-items-center">
        <div class="col-md-6 text-center">
          <img src="@/assets/search_duck.png" alt="Duck" class="duck-image" />
        </div>

        <div class="col-md-6">
          <div class="content-wrapper">
            <h1 class="text-center mb-3">FIND YOUR ROOM</h1>

            <div class="input-group mb-3 custom-search-group">
              <span class="input-group-text bg-white border-end-0">
                <i class="fas fa-search text-muted"></i>
              </span>
              <input
                type="text"
                v-model="searchQuery"
                class="form-control border-start-0 ps-0 shadow-none"
                placeholder="Search Room..."
              />
              <button
                @click="handleSearch"
                class="btn btn-primary custom-search-btn"
              >
                Search
              </button>
            </div>

            <div class="row g-2">
              <div class="col-6">
                <div class="dropdown">
                  <button
                    class="form-select custom-input text-start d-flex align-items-center justify-content-between"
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
                      v-for="option in ['Lab', 'Lecture', 'Meeting', 'Studio']"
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
                  class="form-control custom-input"
                />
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
  console.log("Type:", selectedType.value); // จะได้ค่า 'meeting', 'conference', หรือ ''
  console.log("Capacity:", capacity.value);
  console.log("-----------------------");

  // TODO: ส่งค่าเหล่านี้ไปเรียก API ต่อไป...
};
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

/* ปรับแต่ง Input Group ให้โค้งมน */
.custom-search-group {
  border-radius: 50px;
  overflow: hidden; /* ตัดขอบให้ปุ่มโค้งตาม */
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.custom-search-btn {
  background-color: #f36f45;
  border: none;
  padding-left: 30px;
  padding-right: 30px;
  font-weight: 600;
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
</style>
