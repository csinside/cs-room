<template>
  <div class="page-container">
    <div class="dashboard-card">
      <div class="search-room">
        <img src="@/assets/search_duck.png" alt="Duck" class="duck-image" />
        <div class="content-wrapper">
          <h1>FIND YOUR ROOM</h1>
          <div class="search-bar-container">
            <svg
              class="search-icon"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2.5"
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
            <input
              type="text"
              v-model="searchQuery"
              placeholder="Search Room..."
              class="search-input"
            />
            <button @click="handleSearch" class="search-btn">Search</button>
          </div>
          <div class="filters-row">
            <div class="filter-pill">
              <select v-model="selectedType" class="filter-select">
                <option value="" disabled selected>Type</option>
                <option value="meeting">Lecture Room</option>
                <option value="conference">Lab Room</option>
                <option value="training">...</option>
              </select>
              <svg
                class="chevron-icon"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fill-rule="evenodd"
                  d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"
                  clip-rule="evenodd"
                />
              </svg>
            </div>
            <div class="filter-pill">
              <input
                type="number"
                v-model="capacity"
                placeholder="Capacity"
                class="capacity-input"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const searchQuery = ref("");
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600&display=swap");

* {
  box-sizing: border-box;
}

.page-container {
  font-family: "Inter", sans-serif;
  position: relative;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-top: 120px;
  padding-left: 110px;
  padding-right: 110px;
}

.dashboard-card {
  display: flex;
  justify-content: center;
}

.duck-image{
    position: absolute;
    left: 0px;
    bottom: 0px;
    height: auto;
    max-width: 100%;
    z-index: 0;
}

.search-room {
  position: relative;
  width: 1069px;
  height: 330px;
  background-color: #4c81e7;
  border-radius: 30px;
  display: flex;
  justify-content: center;
  padding-left: 140px;
  padding-right: 150px;
  padding-top: 16px;
  padding-bottom: 16px;
  overflow: hidden;
}
.content-wrapper {
  width: 348px;
  height: 195px;
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  width: fit-content;
  max-width: 100%;
  padding-top: 8px;
  flex-direction: column;
}
.content-wrapper h1 {
  font-family: "Inter", sans-serif;
  font-size: 24px;
  color: white;
  padding-bottom: 0;
  /* line-height: 1; */
}

.search-bar-container {
  display: flex;
  align-items: center;
  background: white;
  border-radius: 50px; /* ทรงแคปซูล */
  padding: 6px 6px 6px 20px; /* padding-right น้อยๆ เพื่อให้ปุ่มชิดขวา */
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  margin-bottom: 15px;
  height: 60px;
}

.search-icon {
  width: 24px;
  height: 24px;
  color: #888;
  margin-right: 10px;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 1.5rem;
  color: #333;
  font-family: "Inter", sans-serif;
}

.search-input::placeholder {
  color: #999;
}
.search-btn {
  border-radius: 50px;
  background-color: #f36f45; /* สีส้มตามภาพ */
  color: white;
  border: none;
  padding: 0 35px;
  height: 100%; /* ให้สูงเท่า container */
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}
.search-btn:hover {
  background-color: #e05d35;
}
.filters-row {
  display: flex;
  gap: 15px; /* ระยะห่างระหว่างกล่อง */
  justify-content: center; /* หรือ flex-start ถ้าอยากให้ชิดซ้าย */
}
.filter-pill {
  flex: 1; /* ขยายให้เต็มพื้นที่เท่าๆ กัน */
  background: white;
  border-radius: 40px;
  height: 50px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  position: relative;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
}

/* Dropdown Select */
.filter-select {
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  font-size: 1rem;
  color: #666;
  appearance: none; /* ซ่อนลูกศร default ของ browser */
  cursor: pointer;
  z-index: 1;
}

.chevron-icon {
  width: 20px;
  height: 20px;
  color: #888;
  position: absolute;
  right: 15px;
  pointer-events: none; /* ให้คลิกทะลุไปโดน select */
}

/* Input Capacity */
.capacity-input {
  width: 100%;
  border: none;
  outline: none;
  font-size: 1rem;
  color: #333;
  text-align: center; /* จัดกลางตามภาพ */
}

.capacity-input::placeholder {
  color: #888;
}

/* --- Responsive --- */
@media (max-width: 600px) {
  .title {
    font-size: 1.8rem;
  }

  .search-bar-container {
    height: 50px;
  }

  .search-btn {
    padding: 0 20px;
    font-size: 1rem;
  }

  .filters-row {
    flex-direction: row; /* ในมือถืออาจจะยังเรียงแนวนอนได้ถ้าจอไม่เล็กมาก */
  }
}
</style>
