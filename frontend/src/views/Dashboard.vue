<template>
  <div class="page-container pt-5">
    <div class="dashboard-card w-100">
      <div class="search-room">
        <div class="row align-items-center g-4">
          <div
            class="col-12 col-lg-6 mb-3 mb-lg-0 d-flex justify-content-center align-items-center"
          >
            <img src="@/assets/duck.png" alt="Duck" class="duck-image" />
          </div>

          <div class="col-12 col-lg-6">
            <div
              class="content-wrapper d-flex flex-column justify-content-center"
            >
              <h4 class="text-center mb-2 fw-bold title-text">
                FIND YOUR ROOM
              </h4>

              <p
                class="text-center text-white mb-3 fw-bold"
                style="font-size: 25px;"
              >
                {{ currentDate }}
              </p>

              <div class="input-group mb-3 custom-search-group w-100">
                <span class="input-group-text bg-white border-end-0 ps-3">
                  <i class="fas fa-search text-muted"></i>
                </span>
                <input
                  type="text"
                  v-model="searchQuery"
                  class="form-control border-start-0 ps-0 shadow-none equal-height"
                  placeholder="Search Room..."
                />
                <button
                  class="btn btn-primary custom-search-btn equal-height fw-bold"
                  @click="clearFilters"
                >
                  Clear
                </button>
              </div>

              <div class="row g-2">
                <div class="col-12 col-sm-6">
                  <div class="dropdown">
                    <button
                      class="form-select custom-input text-start d-flex align-items-center justify-content-between equal-height w-100"
                      type="button"
                      data-bs-toggle="dropdown"
                      data-bs-auto-close="outside"
                      aria-expanded="false"
                    >
                      <span
                        :class="selectedTypes.length === 0 ? 'text-muted' : ''"
                        class="text-truncate pe-2 px-3"
                      >
                        {{
                          selectedTypes.length === 0
                            ? "Room Type"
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
                              class="form-check-label w-100 cursor-pointer"
                              :for="`type-${option}`"
                            >
                              {{ option }}
                            </label>
                          </div>
                        </div>
                      </li>
                    </ul>
                  </div>
                </div>
                <div class="col-12 col-sm-6">
                  <input
                    type="number"
                    v-model="capacity"
                    class="form-control custom-input equal-height w-100 text-start ps-3"
                    placeholder="Capacity"
                    min="1"
                    style="text-indent: 12px;"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="room-list-container mt-4">
        <LoadingScreen :isLoading="isLoading"message="Loading Data . . ." mode="spin" speed="0.1s"/>
        <div class="d-flex justify-content-end mb-3 gap-2 px-2" v-if="isAdmin">
          <template v-if="!isSelectionMode">
            <button
              class="btn custom-btn-green px-4shadow-sm"
              @click="createRoom"
            >
              Create
            </button>
            <button
              class="btn custom-btn-blue px-4 shadow-sm"
              @click="startSelection"
            >
              Select
            </button>
          </template>

          <template v-else>
            <button
              class="btn custom-btn-blue px-4 shadow-sm"
              @click="toggleSelectAll"
            >
              {{ isAllSelected ? "Deselect All" : "Select All" }}
            </button>
            <button
              class="btn btn-danger px-4 shadow-sm button-size"
              :disabled="selectedRoomIds.length === 0"
              @click="deleteSelected"
            >
              Delete ({{ selectedRoomIds.length }})
            </button>
            <button
              class="btn btn-secondary px-4 shadow-sm button-size"
              @click="cancelSelection"
            >
              Cancel
            </button>
          </template>
        </div>

        <div class="row g-3" v-if="filteredRooms.length > 0">
          <div
            class="col-12 col-lg-6"
            v-for="room in filteredRooms"
            :key="room.room_name"
          >
            <div
              class="card room-card border-0 shadow-sm position-relative"
              @click="handleCardClick(room.room_name)"
            >
              <div class="row g-0 h-100">
                <div class="col-12 col-sm-6 col-md-7 img-col position-relative">
                  <div class="img-wrapper h-100">
                    <img
                      :src="room.thumbnail"
                      :alt="room.room_name"
                      class="room-img"
                    />
                  </div>

                  <div v-if="isSelectionMode" class="selection-overlay">
                    <div
                      class="selection-circle"
                      :class="{
                        active: selectedRoomIds.includes(room.room_name),
                      }"
                    >
                      <i
                        class="fas fa-check text-white"
                        v-if="selectedRoomIds.includes(room.room_name)"
                      ></i>
                    </div>
                  </div>
                </div>

                <div class="col-12 col-sm-6 col-md-5">
                  <div
                    class="card-body d-flex flex-column justify-content-center h-100 py-3 px-3 px-sm-2 px-md-4 position-relative"
                  >
                    <div
                      class="position-absolute top-0 end-0 mt-3 me-3"
                      v-if="!isSelectionMode && isAdmin"
                    >
                      <div class="dropdown">
                        <i
                          class="fas fa-ellipsis text-muted cursor-pointer"
                          data-bs-toggle="dropdown"
                          aria-expanded="false"
                          @click.stop
                        ></i>

                        <ul
                          class="dropdown-menu dropdown-menu-end border-0 shadow custom-dropdown-menu"
                        >
                          <li>
                            <a
                              class="dropdown-item d-flex align-items-center py-2"
                              href="#"
                              @click.stop.prevent="editRoom(room.room_name)"
                            >
                              <i class="fas fa-pen me-3"></i> Edit
                            </a>
                          </li>
                          <li>
                            <a
                              class="dropdown-item d-flex align-items-center py-2"
                              href="#"
                              @click.stop="deleteSingle(room.room_name)"
                            >
                              <i class="fas fa-trash me-3"></i> Delete
                            </a>
                          </li>
                        </ul>
                      </div>
                    </div>

                    <h5 class="room-title mb-2 mb-md-3">
                      {{ room.room_name }}
                    </h5>

                    <div class="room-info">
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <img
                          :src="`../src/assets/${room.type}-blue.png`"
                          @error="
                            $event.target.src =
                              'https://cdn-icons-png.flaticon.com/512/2995/2995456.png'
                          "
                          alt="Type"
                          class="me-2 icon-img"
                        />
                        <span class="small-text">{{ room.type }}</span>
                      </div>
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <img
                          src="../assets/capacity-blue.png"
                          @error="
                            $event.target.src =
                              'https://cdn-icons-png.flaticon.com/512/11502/11502334.png'
                          "
                          alt="Capacity"
                          class="me-2 icon-img"
                        />
                        <span class="small-text"
                          >{{ room.capacity }} People</span
                        >
                      </div>
                      <div class="d-flex align-items-center text-secondary">
                        <img
                          src="../assets/floor-blue.png"
                          @error="
                            $event.target.src =
                              'https://cdn-icons-png.flaticon.com/512/2554/2554936.png'
                          "
                          alt="Floor"
                          class="me-2 icon-img"
                        />
                        <span class="small-text">{{
                          getFloor(room.room_name)
                        }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="!isLoading" class="text-center py-5 not-found-wrapper">
          <i
            class="fas fa-box-open text-muted mb-3"
            style="font-size: 40px"
          ></i>
          <h5 class="text-muted fw-bold">No Room Found</h5>
          <p class="text-secondary">
            Please try adjusting your search criteria.
          </p>
        </div>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div
      v-if="showDeleteModal"
      class="custom-modal-overlay"
      @click.self="showDeleteModal = false"
    >
      <div class="custom-modal-content animate-pop">
        <div class="modal-icon-wrapper delete-bg">
          <i class="fas fa-trash-alt"></i>
        </div>
        <h2 class="modal-title">Delete Room</h2>
        <p class="modal-description">Please confirm the deletion of the selected room.</p>
        <div class="room-list-scroll custom-scroll mb-3">
          <div v-for="(room, index) in roomsToDelete" :key="room" :class="['text-secondary fw-bold py-1', index !== roomsToDelete.length - 1 ? 'border-bottom' : '']">
            {{ room }}
          </div>
        </div>
        <div class="d-flex gap-3">
          <button @click="showDeleteModal = false" class="btn-modal-action btn-cancel">Cancel</button>
          <button @click="confirmDeleteAction" class="btn-modal-action btn-delete">Delete</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/services/useAuth";
import api from "@/services/api";
import LoadingScreen from '@/components/Loading_screen.vue';
const isLoading = ref(true); 

const router = useRouter();
const { currentRole } = useAuth();

// --- Reactive State ---
const searchQuery = ref("");
const selectedTypes = ref([]);
const capacity = ref("");
const isSelectionMode = ref(false);
const selectedRoomIds = ref([]);
const error_message = ref("");
const rooms = ref([]);
const roomImages = ref([]);
const showDeleteModal = ref(false);
const roomsToDelete = ref([]);

const currentDate = computed(() => {
  const date = new Date();
  return date.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
});

// Mock Data
//const rooms = ref([
//  { id: 1, name: "CSB100", type: "Lecture", capacity: 200, floor: "1st floor", image: "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=800&q=80" },
//  { id: 2, name: "LAB202", type: "Laboratory", capacity: 40, floor: "2nd floor", image: "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=800&q=80" },
//  { id: 3, name: "MTG301", type: "Meeting", capacity: 10, floor: "3rd floor", image: "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=800&q=80" },
//  { id: 4, name: "STD404", type: "Studio", capacity: 20, floor: "4th floor", image: "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&w=800&q=80" },
//]);
//const filteredRooms = computed(() => {
//  return rooms.value.filter((room) => {
//    const matchName = searchQuery.value ? room.name.toLowerCase().includes(searchQuery.value.toLowerCase()) : true;
//    const matchType = selectedTypes.value.length > 0 ? selectedTypes.value.includes(room.type) : true;
//    const matchCapacity = capacity.value ? room.capacity >= Number(capacity.value) : true;
//    return matchName && matchType && matchCapacity;
//  });
//});

// const fetchRooms = async () => {
//   error_message.value = "";
//   try {
//     const params = {
//       room_name: searchQuery.value || undefined,
//       capacity: capacity.value || undefined,
//     };

//     const queryString = new URLSearchParams(params);
//     selectedTypes.value.forEach((type) =>
//       queryString.append("room_type", type),
//     );

//     //const response = await api.get(`/room?${queryString.toString()}`);
//     const response = await api.get(`/room`);
//     rooms.value = response.data;
//   } catch (error) {
//     console.error("Room Fetching Error:", error.response?.data);
//     error_message.value =
//       error.response?.data?.detail || "We have problem at server";
//   }
// };

//const fetchRooms = async () => {
//  error_message.value = "";
//  try {
//    // ดึงห้องทั้งหมดมาทีเดียว
//    const response = await api.get(`/room`);
//    rooms.value = response.data;
//  } catch (error) {
//    console.error("Room Fetching Error:", error.response?.data);
//    error_message.value = error.response?.data?.detail || "We have problem at server";
//  }
//};

// TODO Not Finish
const fetchRooms = async () => {
  error_message.value = "";
  try {
    const response = await api.get(`/room`);
    // Map rooms and pre-fetch/assign thumbnail property
    const roomsData = response.data;
    
    // Assigning a placeholder initially or fetching properly
    rooms.value = roomsData.map(room => ({
      ...room,
      thumbnail: "" // We will fill this next
    }));

    // Fetch thumbnails for each room
    const imagePromises = rooms.value.forEach(async (room, index) => {
      try {
        console.log(room.room_id);
        const imgRes = await api.get(`/room/get_single_image/${room.room_name}`, {
          responseType: 'blob' // <--- THIS IS CRITICAL
        });
        rooms.value[index].thumbnail = imgRes.data; 
      } catch (error) {
        // Fallback image if API fails
        rooms.value[index].thumbnail = "https://imgs.search.brave.com/F5w78kXbCdkZHcXN0rXhPvNhj17qqORY6d8aqScVwDw/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly90aHVt/YnMud2JtLmltL3B3/L3NtYWxsLzEyN2Fh/MjAwZTdjZTgzNGM4/NzAxYzA5MzAwN2Yw/ODgwLmpwZw";
        console.error("Fetching Room Image Error:", error.response?.data);
      }
    });
    await Promise.all(imagePromises);
  } catch (error) {
    console.error("Room Fetching Error:", error.response?.data);
    error_message.value = error.response?.data?.detail || "Server Error";
  }
};

// เฝ้าดูการติ๊กเลือกประเภท (ไม่ต้องหน่วงเวลา เพราะเป็นการคลิก)
watch(
  selectedTypes,
  () => {
    fetchRooms();
  },
  { deep: true },
); // ใส่ deep: true เพื่อให้จับการเปลี่ยนแปลงใน Array ได้

// ฟังก์ชันล้างค่าการค้นหา
const clearFilters = () => {
  searchQuery.value = "";
  selectedTypes.value = [];
  capacity.value = "";
};

const getFloor = (room_name) => {
  if (!room_name) return "-";

  const match = room_name.match(/\d/); // ใช้ Regex หาตัวเลขตัวแรก
  if (match) {
    const floor_num = match[0];
    if (floor_num === "1") return "1st floor";
    if (floor_num === "2") return "2nd floor";
    if (floor_num === "3") return "3rd floor";
    return `${floor_num}th floor`;
  }
  return "-";
};

// --- Computed Properties ---
const isAdmin = computed(() => currentRole.value === "admin");

// const filteredRooms = computed(() => rooms.value);

// เปลี่ยน filteredRooms ให้ทำหน้าที่กรองตามตัวแปรค้นหา
const filteredRooms = computed(() => {
  return rooms.value.filter((room) => {
    // 1. กรองชื่อห้อง (ถ้าพิมพ์ก็ให้หา ถ้าไม่พิมพ์ก็ผ่าน)
    const matchName = searchQuery.value
      ? room.room_name.toLowerCase().includes(searchQuery.value.toLowerCase())
      : true;

    // 2. กรองประเภทห้อง (ถ้าเลือกก็หา ถ้าไม่เลือกก็ผ่าน)
    const matchType =
      selectedTypes.value.length > 0
        ? selectedTypes.value.includes(room.type)
        : true;

    // 3. กรองจำนวนคน (ถ้ากรอกมา ให้หาห้องที่มี capacity มากกว่าหรือเท่ากับที่ระบุ)
    const matchCapacity = capacity.value
      ? room.capacity >= Number(capacity.value)
      : true;

    // ห้องนี้จะแสดงก็ต่อเมื่อผ่านทุกเงื่อนไข
    return matchName && matchType && matchCapacity;
  });
});

const isAllSelected = computed(() => {
  return (
    filteredRooms.value.length > 0 &&
    selectedRoomIds.value.length === filteredRooms.value.length
  );
});

// --- Action Functions ---

// 1. ไปหน้า Create Room
const createRoom = () => {
  router.push({ name: "CreateRoom" });
};

// 2. ไปหน้า Edit Room (รับ ID มาด้วย)
const editRoom = (room_name) => {
  router.push({
    name: "EditRoom",
    params: { id: room_name },
  });
};

// 3. คลิกที่การ์ด (ไปหน้า Detail หรือ เลือกการ์ด)
const handleCardClick = (room_name) => {
  if (isSelectionMode.value) {
    const index = selectedRoomIds.value.indexOf(room_name);
    if (index === -1) selectedRoomIds.value.push(room_name);
    else selectedRoomIds.value.splice(index, 1);
  } else {
    // ไปหน้า Detail (ใช้ name: 'RoomDetail' ตามที่ตั้งใน router)
    router.push({ name: "room-detail", params: { id: room_name } });
  }
};

const startSelection = () => {
  isSelectionMode.value = true;
  selectedRoomIds.value = [];
};

const cancelSelection = () => {
  isSelectionMode.value = false;
  selectedRoomIds.value = [];
};

const toggleSelectAll = () => {
  if (isAllSelected.value) {
    selectedRoomIds.value = [];
  } else {
    selectedRoomIds.value = filteredRooms.value.map((r) => r.room_name);
  }
};

const deleteSelected = () => {
  if (selectedRoomIds.value.length === 0) return;
  roomsToDelete.value = [...selectedRoomIds.value];
  showDeleteModal.value = true;
};

const deleteSingle = (room_name) => {
  roomsToDelete.value = [room_name];
  showDeleteModal.value = true;
};

const confirmDeleteAction = async () => {
  try {
    await Promise.all(roomsToDelete.value.map((name) => api.delete(`/admin/${name}`)));
    await fetchRooms();
    cancelSelection();
    showDeleteModal.value = false;
    roomsToDelete.value = [];
  } catch (error) {
    console.error("Failed to delete:", error);
  }
};

onMounted( async () => {
  await fetchRooms();
  isLoading.value = false;
});
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600;700&display=swap");

/* === Layout === */
.page-container {
  font-family: "Inter", sans-serif;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  display: flex;
  justify-content: center;
}

.room-list-container {
  margin-top: 1.5rem;
  position: relative; 
  min-height: 450px;   
  width: 100%;
}

@media (min-width: 992px) {
  .page-container {
    padding-top: 80px;
    padding-left: 50px;
    padding-right: 50px;
  }
}
.dashboard-card {
  max-width: 1069px;
  margin: 0 auto;
}

/* === Search Section === */
.search-room {
  background: url("@/assets/search-bg.png");
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  border-radius: 30px;
  padding: 30px 20px;
  min-height: 330px;
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border: 2px solid #ffffff;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15);
}
@media (min-width: 992px) {
  .search-room {
    padding: 16px 80px;
  }
}
.duck-image {
  max-height: 220px;
  object-fit: contain;
}
@media (min-width: 992px) {
  .duck-image {
    max-height: 350px;
  }
}
.title-text {
  font-size: 32px;
  color: white;
  letter-spacing: 1.5px;
  margin-bottom: 4px;
}

.date-text {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.85);
  font-weight: 300;
  letter-spacing: 0.5px;
  margin-bottom: 24px;
}
/* === Inputs === */
.custom-search-group {
  border-radius: 22px;
  overflow: hidden;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
}
.custom-search-btn {
  background-color: #f36f45;
  border: none;
  color: white;
  font-weight: 600;
}
.custom-search-btn:hover {
  background-color: #e05d35;
}

.custom-clear-btn {
  background-color: #cbd5e1;
  border: none;
  padding: 0 20px;
  font-weight: 600;
  color: #475569;
  transition: all 0.2s;
}

.custom-clear-btn:hover {
  background-color: #94a3b8;
  color: white;
}
.custom-input {
  border-radius: 50px;
  border: none;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  text-align: center;
}
.equal-height {
  height: 45px;
}
.cursor-pointer {
  cursor: pointer;
}

/* === Room Cards === */
/* 1. กำหนดขนาดของกล่อง Card หลัก */
.room-card {
  height: 220px; /* กำหนดความสูงของการ์ดตายตัวเลย (ปรับตัวเลขได้ตามต้องการ) */
  /* max-width: 500px; ใส่ถ้าต้องการจำกัดความกว้างสูงสุด */

  border-radius: 20px;
  overflow: hidden; /* สำคัญมาก: บังคับให้ทุกอย่างที่เกินกรอบนี้ (เช่น รูป) ถูกตัดทิ้งไป ไม่ให้ล้น */
  transition:
    transform 0.2s,
    box-shadow 0.2s;
  background: white;
}

.room-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1) !important;
  cursor: pointer;
}

/* 2. บังคับให้คอลัมน์และ Wrapper ของรูปสูงเต็มกล่อง 100% */
.img-col {
  height: 100%;
}

.img-wrapper {
  width: 100%;
  height: 100%;
}

/* 3. จัดการรูปภาพให้อยู่ในกรอบที่เราฟิคไว้ */
.room-img {
  width: 100%;
  height: 100%;
  object-fit: cover; /* หัวใจสำคัญ: ทำให้รูปซูมและครอบ (Crop) พอดีกับกรอบโดยไม่เสียสัดส่วนหรือยืดเบี้ยว */
  object-position: center; /* ให้จุดศูนย์กลางของรูปอยู่ตรงกลางกรอบเสมอ */
}

/* 4. จัดการ Responsive สำหรับจอมือถือ (เพราะจอมือถือรูปจะไปอยู่ด้านบน ข้อความอยู่ด้านล่าง) */
@media (max-width: 575.98px) {
  .room-card {
    height: auto; /* ปลดล็อคความสูงของการ์ด ให้ยืดตามเนื้อหา */
  }

  .img-col {
    height: 200px; /* ฟิคเฉพาะความสูงของรูปตอนอยู่บนมือถือ */
  }
}

.room-title {
  color: #4c81e7;
  font-weight: 700;
  font-size: 24px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.small-text {
  font-size: 16px;
}
.icon-img {
  width: 24px;
  height: 24px;
  object-fit: contain;
}
.not-found-wrapper {
  margin: 100px 0;
}

/* === Admin & Selection Styles === */
.custom-btn-green {
  width: 125px;
  height: 55px;
  background-color: #55c02b;
  color: white;
  border: none;
  font-weight: 600;
  border-radius: 13px;
}
.custom-btn-green:hover {
  background-color: #46a322;
  color: white;
}

.custom-btn-blue {
  background-color: #3b6bdc;
  color: white;
  border: none;
  font-weight: 600;
  border-radius: 13px;
  width: 125px;
  height: 55px;
}
.custom-btn-blue:hover {
  background-color: #3158b8;
  color: white;
}

/* Selection Circle */
.selection-overlay {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
}
.selection-circle {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 2px solid white;
  background-color: rgba(0, 0, 0, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}
.selection-circle.active {
  background-color: #4c81e7;
  border-color: #4c81e7;
}
.selection-circle i {
  font-size: 14px;
}

/* Three Dots */
.fa-ellipsis {
  font-size: 1.5rem;
  transition: color 0.2s;
}
.fa-ellipsis:hover {
  color: #4c81e7 !important;
}
.button-size {
  border: none;
  font-weight: 600;
  border-radius: 13px;
  width: 125px;
  height: 55px;
}

/* เพิ่ม CSS ใหม่สำหรับ Dropdown */
.custom-dropdown-menu {
  border-radius: 16px !important; /* ความโค้งของกล่อง */
  padding: 8px !important;
  min-width: 160px;
  margin-top: 10px !important; /* เว้นระยะห่างจากจุด 3 จุด */
}

.dropdown-item {
  color: #64748b; /* สีเทาตามรูป */
  font-weight: 500;
  border-radius: 8px; /* ความโค้งของแถบเลือก */
  font-size: 15px;
  transition: all 0.2s;
}

.dropdown-item:hover {
  background-color: #f1f5f9; /* สีพื้นหลังตอนเอาเมาส์ชี้ */
  color: #4c81e7; /* เปลี่ยนสีตัวอักษรเป็นสีธีม */
}

.dropdown-item i {
  font-size: 14px;
  width: 20px; /* จัดไอคอนให้ตรงกันแนวตั้ง */
  text-align: center;
}

/* Modal Styles */
.custom-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1050;
}

.custom-modal-content {
  background: white;
  width: 90%;
  max-width: 440px;
  padding: 60px 30px 30px 30px;
  border-radius: 20px;
  position: relative;
  text-align: center;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  overflow: visible;
}

.modal-icon-wrapper {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  position: absolute;
  top: -40px;
  left: 50%;
  transform: translateX(-50%);
  color: white;
  font-size: 35px;
}

.delete-bg {
  background-color: #dc3545;
}

.modal-title {
  font-weight: 800;
  font-size: 24px;
  color: #333;
  margin-bottom: 10px;
}

.modal-description {
  font-size: 15px;
  color: #666;
  line-height: 1.5;
  margin-bottom: 15px;
}

.room-list-scroll {
  max-height: 150px;
  overflow-y: auto;
  background: #f8f9fa;
  border-radius: 10px;
  padding: 10px;
  margin-bottom: 20px;
}

.btn-modal-action {
  border: none;
  border-radius: 10px;
  padding: 10px 0;
  font-weight: 700;
  font-size: 15px;
  flex: 1;
  transition: background-color 0.2s;
  color: white;
}

.btn-cancel {
  background-color: #6c757d;
}
.btn-cancel:hover {
  background-color: #5a6268;
}

.btn-delete {
  background-color: #dc3545;
}
.btn-delete:hover {
  background-color: #c82333;
}

.animate-pop {
  animation: popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

@keyframes popIn {
  0% { transform: scale(0.8); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}

.custom-scroll::-webkit-scrollbar {
  width: 4px;
}
.custom-scroll::-webkit-scrollbar-thumb {
  background-color: #ccc;
  border-radius: 4px;
}
</style>
