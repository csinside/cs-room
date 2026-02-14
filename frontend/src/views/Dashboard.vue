<template>
  <div class="page-container pt-5">
    <div class="dashboard-card w-100">
      <div class="search-room">
        <div class="row align-items-center g-4">
          <div
            class="col-12 col-lg-6 mb-3 mb-lg-0 d-flex justify-content-center align-items-center"
          >
            <img src="@/assets/search_duck.png" alt="Duck" class="duck-image" />
          </div>

          <div class="col-12 col-lg-6">
            <div
              class="content-wrapper d-flex flex-column justify-content-center"
            >
              <h4 class="text-center text-lg-start mb-3 fw-bold title-text">
                FIND YOUR ROOM
              </h4>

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
                <button class="btn btn-primary custom-search-btn equal-height">
                  Search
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
                    placeholder="Capacity of Room"
                    class="form-control custom-input equal-height w-100 text-start ps-3"
                    min="0"
                    step="1"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="room-list-container mt-4">
        <div class="row g-3" v-if="filteredRooms.length > 0">
          <div
            class="col-12 col-lg-6"
            v-for="room in filteredRooms"
            :key="room.id"
          >
            <div
              class="card room-card border-0 shadow-sm h-100"
              @click="go_to_room_detail(room.id)"
            >
              <div class="row g-0 h-100">
                <div class="col-12 col-sm-6 col-md-7 img-col">
                  <div class="img-wrapper h-100">
                    <img :src="`../assets/duck.png`" :alt="room.name" class="room-img" />
                  </div>
                </div>

                <div class="col-12 col-sm-6 col-md-5">
                  <div
                    class="card-body d-flex flex-column justify-content-center h-100 py-3 px-3 px-sm-2 px-md-4"
                  >
                    <h5 class="room-title mb-2 mb-md-3">{{ room.name }}</h5>

                    <div class="room-info">
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <!-- <i class="fas fa-chalkboard-user icon-width me-2"></i> -->
                        <!-- src="../assets/Lecture-blue.png"  -->
                        <img 
                          :src="`../assets/${ room.type }-blue.png`"
                          alt="Room Icon" 
                          class="me-2"
                          style="width: 24px; height: 24px; object-fit: contain;" 
                        />
                        <span class="small-text">{{ room.type }}</span>
                      </div>
                      <div
                        class="d-flex align-items-center mb-2 text-secondary"
                      >
                        <!-- <i class="fas fa-user-group icon-width me-2"></i> -->
                        <img 
                          src="../assets/capacity-blue.png" 
                          alt="Capacity Icon" 
                          class="me-2"
                          style="width: 24px; height: 24px; object-fit: contain;" 
                        />
                        <span class="small-text"
                          >{{ room.capacity }} People</span
                        >
                      </div>
                      <div class="d-flex align-items-center text-secondary">
                        <!-- <i class="fas fa-layer-group icon-width me-2"></i> -->
                         <img 
                          src="../assets/floor-blue.png" 
                          alt="Floor Icon" 
                          class="me-2"
                          style="width: 24px; height: 24px; object-fit: contain;" 
                        />
                        <span class="small-text">{{ room.floor }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-else class="text-center py-5" style="margin: 175px;">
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
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();

const searchQuery = ref("");
const selectedTypes = ref([]);
const capacity = ref("");

// ข้อมูลดิบ (Master Data)
const rooms = ref([
  {
    id: 1,
    name: "CSB100",
    type: "Lecture",
    capacity: 200,
    floor: "1st floor",
    image:
      "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 2,
    name: "LAB202",
    type: "Laboratory",
    capacity: 40,
    floor: "2nd floor",
    image:
      "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 3,
    name: "MTG301",
    type: "Meeting",
    capacity: 10,
    floor: "3rd floor",
    image:
      "https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
  {
    id: 4,
    name: "STD404",
    type: "Studio",
    capacity: 20,
    floor: "4th floor",
    image:
      "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80",
  },
]);

const filteredRooms = computed(() => {
  return rooms.value.filter((room) => {
    // กรองตามชื่อ
    const matchName = searchQuery.value
      ? room.name.toLowerCase().includes(searchQuery.value.toLowerCase())
      : true;

    const matchType =
      selectedTypes.value.length > 0
        ? selectedTypes.value.includes(room.type)
        : true;

    // กรองตามความจุ
    const matchCapacity = capacity.value
      ? room.capacity >= Number(capacity.value)
      : true;

    return matchName && matchType && matchCapacity;
  });
});

const go_to_room_detail = (id) => {
  console.log(id);
  // สั่งให้ router เปลี่ยนหน้าไปที่ path /room_detail/ตามด้วยไอดี
  router.push(`/room_detail/${id}`);
};
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;600;700&display=swap");

.page-container {
  font-family: "Inter", sans-serif;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  display: flex;
  justify-content: center;
}

/* Tablet & Desktop Layout */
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

/* --- Search Room Section --- */
.search-room {
  background-color: #4c81e7;
  border-radius: 30px;
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 30px 20px;
}

@media (min-width: 992px) {
  .search-room {
    min-height: 330px;
    padding: 16px 80px;
  }
}

.duck-image {
  max-height: 180px;
  object-fit: contain;
  transition: transform 0.3s;
}

@media (min-width: 992px) {
  .duck-image {
    max-height: 260px;
  }
}

.title-text {
  font-size: 24px;
  color: white;
}
@media (min-width: 992px) {
  .title-text {
    font-size: 32px;
  }
}

/* Input Styles */
.custom-search-group {
  border-radius: 22px;
  overflow: hidden;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
}

.custom-search-btn {
  background-color: #f36f45;
  border: none;
  padding: 0 20px;
  font-weight: 600;
  color: white;
  transition: background 0.2s;
}
.custom-search-btn:hover {
  background-color: #e05d35;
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

/* --- Room List Section --- */
.room-list-container {
  width: 100%;
  padding-bottom: 50px;
}

.room-card {
  border-radius: 20px;
  overflow: hidden;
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

.room-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  min-height: 200px;
}

@media (max-width: 576px) {
  .room-img {
    height: 200px;
  }
}

.room-title {
  color: #4c81e7;
  font-weight: 700;
  font-size: 20px;
}

@media (min-width: 768px) {
  .room-title {
    font-size: 24px;
  }
}

@media (min-width: 1200px) {
  .room-title {
    font-size: 28px;
  }
}

.icon-width {
  width: 24px;
  text-align: center;
}

.small-text {
  font-size: 14px;
}
@media (min-width: 768px) {
  .small-text {
    font-size: 16px;
  }
}

.page-container {
  font-family: "Inter", sans-serif;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  display: flex;
  justify-content: center;

  padding-top: 80px;
}

/* Tablet & Desktop Layout */
@media (min-width: 992px) {
  .page-container {
    padding-top: 80px;
    padding-left: 50px;
    padding-right: 50px;
  }
}
</style>
