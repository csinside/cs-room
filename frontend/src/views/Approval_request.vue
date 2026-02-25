<template>
  <div class="page-container">
    <div class="status-summary-cards">
      <div
        class="card-wrapper card-item"
        :class="{ dimmed: currentFilter !== 'all' }"
        @click="setFilter('all')"
      >
        <img src="../assets/total_reservation.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-total-reservation">{{ stats.total }}</h2>
        </div>
      </div>
      <div
        class="card-wrapper card-item"
        :class="{ dimmed: currentFilter !== 'Pending' }"
        @click="setFilter('Pending')"
      >
        <img src="../assets/pending.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-pending">{{ stats.pending }}</h2>
        </div>
      </div>
      <div
        class="card-wrapper card-item"
        :class="{ dimmed: currentFilter !== 'Approve' }"
        @click="setFilter('Approve')"
      >
        <img src="../assets/approved.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-approved">{{ stats.approved }}</h2>
        </div>
      </div>
      <div
        class="card-wrapper card-item"
        :class="{ dimmed: currentFilter !== 'Rejected' }"
        @click="setFilter('Rejected')"
      >
        <img src="../assets/rejected.png" alt="icon" class="size-cards" />
        <div class="card-text">
          <h2 class="number-rejected">{{ stats.rejected }}</h2>
        </div>
      </div>
    </div>

    <div class="recent-header">
      <h2 class="recent">Pending Approval</h2>
      <div class="dropdown">
        <button
          class="btn bg-white border d-flex align-items-center gap-2 shadow-sm"
          type="button"
          data-bs-toggle="dropdown"
          aria-expanded="false"
          data-bs-offset="0, 10"
          style="
            border-radius: 10px;
            padding: 10px 20px;
            color: #4c67eb;
            font-weight: 600;
            font-size: 16px;
          "
        >
          {{ roomTypeLabels[selectedRoomType] }}
          <i class="fas fa-chevron-down ms-2" style="font-size: 0.8em"></i>
        </button>

        <ul class="dropdown-menu shadow-lg border-0 rounded-4 p-2 animate-slide">
          <li v-for="(label, key) in roomTypeLabels" :key="key">
            <a
              class="dropdown-item rounded px-3 py-2"
              :class="{ 'active-item': selectedRoomType === key }"
              :style="{ color: selectedRoomType === key ? '' : '#888888' }"
              href="#"
              @click.prevent="selectedRoomType = key"
            >
              {{ label }}
            </a>
          </li>
        </ul>
      </div>
    </div>

    <div class="reservation-list" v-if="paginatedData.length > 0">
      <div
        v-for="item in paginatedData"
        :key="item.id"
        class="reservation-row position-relative"
        @click="openDetailModal(item)"
        style="cursor: pointer"
      >
        <div class="col-icon">
          <div :class="['icon-bg', item.admin_approved]">
            <img
              :src="getRoomIcon(item.room_type, item.admin_approved)"
              alt="room icon"
              class="room-icon-img"
            />
          </div>
        </div>
        <div class="col-title">
          <div class="title-main">{{ item.title }}</div>
          <div class="sub-detail">
            {{ item.room_name }} • {{ item.room_type }} • {{ item.floor }}
          </div>
        </div>
        <div class="col-datetime">
          <div class="date">{{ item.date }}</div>
          <div class="time">{{ item.time }}</div>
        </div>
        <div class="col-username">
          <div class="date">{{ item.email }}</div>
        </div>
        <div class="col-request-size">
          <span class="status-tag request-gray">
            ●
            {{
              item.is_multiple_request
                ? item.multiple_request_details.all_date?.length || 1
                : 1
            }}
            {{
              item.is_multiple_request &&
              (item.multiple_request_details.all_date?.length || 0) > 1
                ? "Requests"
                : "Request"
            }}
            for {{ item.room_name }}
          </span>
        </div>
        <div class="col-status">
          <span :class="['status-tag', item.admin_approved]">
            ● {{ item.professor_approved }}
          </span>
        </div>

        <div class="col-actions">
          <template v-if="item.filterCategory === 'Pending'">
            <button class="btn btn-approve" @click.stop="handleApprove(item)">
              Approve
            </button>
            <button class="btn btn-reject" @click.stop="handleReject(item)">
              Reject
            </button>
          </template>
        </div>
      </div>
    </div>

    <transition name="modal-slide">
      <div
        v-if="showConfirmReject"
        class="modal-overlay"
        @click.self="showConfirmReject = false"
      >
        <div class="modal-content border-0 p-4" style="border-radius: 24px; width: 480px">
          <h4 class="fw-bold text-center mb-1 text-danger">Reject Reservation</h4>
          <p
            class="text-center text-secondary small mb-3 mt-2 pb-1"
            style="font-size: 16px"
          >
            {{ selectedItem?.room_name }}
          </p>

          <div
            class="border p-4 mb-4"
            style="
              border-width: 1px;
              border-radius: 16px;
              background-color: #f9fafb;
              border-color: #f5f6f7 !important;
            "
          >
            <div class="mb-3">
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Title</label
              >
              <div class="fw-bold text-secondary" style="font-size: 15px">
                {{ selectedItem?.title }}
              </div>
            </div>
            <div class="mb-3">
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Purpose</label
              >
              <div class="text-secondary" style="font-size: 15px; line-height: 1.5">
                {{ selectedItem?.purpose }}
              </div>
            </div>
            <div class="row g-3">
              <div class="col-6">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Date</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ selectedItem?.date }}
                </div>
              </div>
              <div class="col-6">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Time</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ selectedItem?.time }}
                </div>
              </div>
            </div>
          </div>

          <div class="mb-4">
            <label class="fw-bold d-block mb-2" style="font-size: 14px; color: #4c67eb"
              >Reason for Rejection <span class="text-danger">*</span></label
            >
            <textarea
              v-model="rejectReason"
              class="form-control bg-light border-0 custom-scroll"
              rows="3"
              placeholder="Please enter the reason for rejecting this request..."
            ></textarea>
          </div>

          <div class="d-flex gap-3">
            <button
              @click="showConfirmReject = false"
              class="btn btn-light text-secondary fw-bold w-100 py-3 shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Cancel
            </button>
            <button
              @click="confirmReject"
              class="btn btn-danger fw-bold w-100 py-3 shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Confirm Reject
            </button>
          </div>
        </div>
      </div>
    </transition>

    <transition name="modal-slide">
      <div
        v-if="showConfirmApprove"
        class="modal-overlay"
        @click.self="showConfirmApprove = false"
      >
        <div class="modal-content border-0 p-4" style="border-radius: 24px; width: 480px">
          <h4 class="fw-bold text-center mb-1" style="color: #4c67eb">
            Approve Reservation
          </h4>
          <p
            class="text-center text-secondary small mb-3 mt-2 pb-1"
            style="font-size: 16px"
          >
            {{ selectedItem?.room_name }}
          </p>

          <div
            class="border p-4 mb-4"
            style="
              border-width: 1px;
              border-radius: 16px;
              background-color: #f9fafb;
              border-color: #f5f6f7 !important;
            "
          >
            <div class="mb-3">
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Title</label
              >
              <div class="fw-bold text-secondary" style="font-size: 15px">
                {{ selectedItem?.title }}
              </div>
            </div>
            <div class="mb-3">
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Purpose</label
              >
              <div class="text-secondary" style="font-size: 15px; line-height: 1.5">
                {{ selectedItem?.purpose }}
              </div>
            </div>
            <div class="row g-3">
              <div class="col-6">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Date</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ selectedItem?.date }}
                </div>
              </div>
              <div class="col-6">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Time</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ selectedItem?.time }}
                </div>
              </div>
            </div>
          </div>

          <div class="d-flex gap-3">
            <button
              @click="showConfirmApprove = false"
              class="btn btn-light text-secondary fw-bold w-100 py-3 shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Cancel
            </button>
            <button
              @click="confirmApproved"
              class="btn btn-primary fw-bold w-100 py-3 shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Confirm Approve
            </button>
          </div>
        </div>
      </div>
    </transition>

    <div
      v-if="showDetailModal"
      class="custom-modal-overlay"
      @click.self="closeDetailModal"
    >
      <div class="custom-modal-content animate-pop">
        <div class="modal-icon-wrapper">
          <i class="fas fa-times"></i>
        </div>
        <h2 class="modal-title">Rejected!</h2>
        <p class="modal-description">{{ detailReason }}</p>
        <button @click="closeDetailModal" class="btn-modal-action">Close</button>
      </div>
    </div>

    <div class="pagination" v-if="paginatedData.length > 0">
      <button @click="currentPage--" :disabled="currentPage === 1" class="page-nav">
        &lt;
      </button>
      <div class="page-numbers">
        <button
          v-for="page in displayedPages"
          :key="page"
          @click="page !== '...' ? (currentPage = page) : null"
          :class="[
            'page-btn',
            { active: currentPage === page, disabled: page === '...' },
          ]"
        >
          {{ page }}
        </button>
      </div>
      <button
        @click="currentPage++"
        :disabled="currentPage >= totalPages"
        class="page-nav"
      >
        &gt;
      </button>
    </div>

    <div v-else class="text-center py-5 not-found-wrapper">
      <i class="fas fa-box-open text-muted mb-3" style="font-size: 40px"></i>
      <h5 class="text-muted fw-bold">No Rooms Available</h5>
      <p class="text-secondary">
        There are currently no rooms available for reservation in the system.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import api from "@/services/api";

import allRoom from "@/moc-data/all_room.json";
import allUser from "@/moc-data/user_request.json";

// State
const requests = ref([]);
const rooms = ref(allRoom);
const users = ref(allUser);

// Filters & Pagination
const currentFilter = ref("all");
const selectedRoomType = ref("all");
const currentPage = ref(1);

const roomTypeLabels = {
  all: "All Room Types",
  Laboratory: "Laboratory",
  Lecture: "Lecture",
  Studio: "Studio",
  Meeting: "Meeting",
};

const setFilter = (status) => {
  currentFilter.value = status;
  currentPage.value = 1;
};

const fetchRequests = async () => {
  try {
    const response = await api.get("/professor/request_list");
    requests.value = response.data;
  } catch (error) {
    console.error("Failed to load reservations:", error);
  }
};
// Transform Data
const allReservations = computed(() => {
  const sortedRequests = [...requests.value].sort((a, b) => {
    // Safely handle missing data and force lowercase for comparison
    const pA = (a.professor_approved || "").toLowerCase();
    const aA = (a.admin_approved || "pending").toLowerCase();
    const pB = (b.professor_approved || "").toLowerCase();
    const aB = (b.admin_approved || "pending").toLowerCase();

    const isAPending = pA !== "rejected" && (pA === "pending" || aA === "pending");
    const isBPending = pB !== "rejected" && (pB === "pending" || aB === "pending");

    if (isAPending && !isBPending) return -1;
    if (!isAPending && isBPending) return 1;

    return new Date(a.date) - new Date(b.date);
  });

  return sortedRequests.map((req) => {
    // Room Type
    const room = rooms.value.find((r) => r.room_name === req.room_name);
    const roomType = room ? room.type : "Unknown";

    // Floor
    let floor = "";
    if (req.room_name && req.room_name.length >= 4) {
      const floorDigit = req.room_name[3];
      let name_floor = "th";
      if (floorDigit === "1") name_floor = "st";
      else if (floorDigit === "2") name_floor = "nd";
      else if (floorDigit === "3") name_floor = "rd";
      floor = floorDigit + name_floor + " floor";
    }

    // Date
    const dateObj = new Date(req.date);
    const date = dateObj.toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });

    // Time
    const time = `${req.start_time.slice(0, 5)} - ${req.end_time.slice(0, 5)}`;

    // Status Logic (Strictly tied to Professor's action)
    let status = "Pending";
    let statusClass = "pending";
    let filterCategory = "Pending";

    const p = (req.professor_approved || "pending").toLowerCase();

    if (p === "pending") {
      status = "Pending Approval";
      statusClass = "pending";
      filterCategory = "Pending";
    } else if (p === "approved") {
      status = "Approved";
      statusClass = "approve"; // Links to the green styling
      filterCategory = "Approve"; // Links to the "Approved" tab
    } else if (p === "rejected") {
      status = "Rejected";
      statusClass = "rejected";
      filterCategory = "Rejected";
    }

    // Email (request_by)
    const email =
      users.value.succeeded_requests && users.value.succeeded_requests.length > 0
        ? users.value.succeeded_requests[0].request_by
        : "Unknown";

    return {
      id: req.request_id,
      title: req.title,
      room_name: req.room_name,
      room_type: roomType,
      floor: floor,
      date: date,
      time: time,
      rawDate: req.date,
      email: req.request_by,
      professor_approved: status, // The text displayed
      admin_approved: statusClass, // The color class used
      filterCategory: filterCategory, // The tab filter used
      is_multiple_request: req.is_multiple_request,
      multiple_request_details: req.multiple_request_details,
      reason: req.rejected_reason,
      purpose: req.propose,
      to_professor: req.to_professor,
      frequency: req.frequency
        ? req.frequency.charAt(0).toUpperCase() + req.frequency.slice(1)
        : req.frequency,
      every: req.every,
      start_time: req.start_time ? req.start_time.slice(0, 5) : "",
      end_time: req.end_time ? req.end_time.slice(0, 5) : "",
      days_of_the_weeks: req.days_of_the_weeks,
      days_of_the_months: req.days_of_the_months,
      months: req.months,
    };
  });
});

// Modals State
const showConfirmReject = ref(false);
const showConfirmApprove = ref(false);
const showDetailModal = ref(false);
const detailReason = ref("");
const rejectReason = ref("");
const selectedItem = ref(null);

// Approve Flow
const handleApprove = (item) => {
  selectedItem.value = item;
  showConfirmApprove.value = true;
};

const confirmApproved = async () => {
  try {
    await api.post(
      "/professor/approved",
      {
        request_id: [selectedItem.value.id],
        comment: { reason: "" },
      },
      { params: { action: "Approved" } }
    );
    await fetchRequests();
    showConfirmApprove.value = false;
    selectedItem.value = null;
  } catch (error) {
    console.error("Failed to approve:", error);
  }
};

const handleReject = (item) => {
  selectedItem.value = item;
  rejectReason.value = "";
  showConfirmReject.value = true;
};

const confirmReject = async () => {
  if (!rejectReason.value.trim()) {
    alert("Please enter a reason for rejection.");
    return;
  }
  try {
    await api.post(
      "/professor/approved",
      {
        request_id: [selectedItem.value.id],
        comment: { reason: rejectReason.value },
      },
      { params: { action: "Rejected" } }
    );
    await fetchRequests();
    showConfirmReject.value = false;
    selectedItem.value = null;
    rejectReason.value = "";
  } catch (error) {
    console.error("Failed to reject:", error);
  }
};

// Read-Only Detail Modal (For checking reject reasons)
const openDetailModal = (item) => {
  if (item.filterCategory === "Rejected") {
    detailReason.value = item.reason || "No specific reason provided.";
    showDetailModal.value = true;
  }
};

const closeDetailModal = () => {
  showDetailModal.value = false;
  detailReason.value = "";
};

// Stats
const stats = computed(() => {
  const data = allReservations.value;
  return {
    total: data.length,
    pending: data.filter((item) => item.filterCategory === "Pending").length,
    approved: data.filter((item) => item.filterCategory === "Approve").length,
    rejected: data.filter((item) => item.filterCategory === "Rejected").length,
  };
});

// Filtered Data
const filteredReservations = computed(() => {
  return allReservations.value.filter((item) => {
    const statusMatch =
      currentFilter.value === "all" || item.filterCategory === currentFilter.value;
    const typeMatch =
      selectedRoomType.value === "all" || item.room_type === selectedRoomType.value;
    return statusMatch && typeMatch;
  });
});

const getRoomIcon = (type, status) => {
  let color = "blue";
  const s = status.toLowerCase();
  if (s === "pending") color = "yellow";
  else if (s === "approve") color = "green";
  else if (s === "rejected") color = "red";
  return new URL(`../assets/${type}-${color}.png`, import.meta.url).href;
};

// Pagination Logic
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * 5;
  const end = start + 5;
  return filteredReservations.value.slice(start, end);
});

const totalPages = computed(() => Math.ceil(filteredReservations.value.length / 5));

const displayedPages = computed(() => {
  const total = totalPages.value;
  const current = currentPage.value;

  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1);

  const pages = [1];
  if (current > 4) pages.push("...");
  else for (let i = 2; i < Math.max(2, current - 1); i++) pages.push(i);

  const start = Math.max(2, current - 1);
  const end = Math.min(total - 1, current + 1);
  for (let i = start; i <= end; i++) pages.push(i);

  if (total - current > 3) pages.push("...");
  else for (let i = end + 1; i < total; i++) pages.push(i);

  if (total > 1) pages.push(total);
  return pages;
});

onMounted(() => {
  fetchRequests();
});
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
  /* padding-top: 10px; */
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
  color: #0f2e72;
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
  color: #003f2d;
}

.number-rejected {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
  color: #77002a;
}

.card-item {
  cursor: pointer;
  transition: transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1), opacity 0.3s ease;
}

.card-item.dimmed {
  opacity: 0.6;
}

.card-item:hover {
  transform: translateY(-10px) scale(1.05);
  z-index: 50;
  opacity: 1;
}

.recent {
  color: #4c67eb;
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
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.active-item {
  background-color: #f0f4ff;
  color: #4c67eb;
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
  padding: 20px 20px;
  border-radius: 15px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.03);
  transition: transform 0.2s;
}

/* จัดสัดส่วน Column */
.col-icon {
  flex: 0.5;
}
.col-title {
  flex: 1.3;
}
.col-datetime {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.col-username {
  flex: 1;
  text-align: center;
}
.col-request-size {
  flex: 1.5;
  text-align: center;
}
.col-status {
  flex: 1.5;
  text-align: center;
}
.col-actions {
  flex: 1;
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.icon-bg {
  width: 45px;
  height: 45px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.icon-bg.pending {
  background-color: #fff0c4;
}
.icon-bg.approve {
  background-color: #d6ffe4;
}
.icon-bg.rejected {
  background-color: #ffd6d6;
}

.room-icon-img {
  width: 25px;
  height: 25px;
  object-fit: contain;
}

.title-main {
  font-size: 16px;
  color: #333;
}
.sub-detail {
  font-size: 15px;
  color: #999;
  margin-top: 4px;
}

.date {
  font-weight: 450;
  color: #444;
}
.time {
  font-size: 15px;
  color: #aaa;
}

/* Status Tags */
.status-tag {
  padding: 5px 15px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}
.status-tag.pending {
  background: #fff0c4;
  color: #c9940f;
}
.status-tag.approve {
  background: #d6ffe4;
  color: #008a3e;
}
.status-tag.rejected {
  background: #ffd6d6;
  color: #c40000;
}
.status-tag.request-gray {
  background: #ededed;
  color: #8e909b;
}

/* Buttons */
.btn {
  padding: 6px 15px;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  font-size: 14px;
  font-weight: medium;
  transition: opacity 0.2s;
}

.btn-approve,
.btn-reject,
.btn-cancel {
  width: 75px;
  padding: 6px 0;
  transition: all 0.2s ease;
}

.btn-approve:hover,
.btn-reject:hover,
.btn-cancel:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  /* font-weight: 600; */
}

.btn-approve {
  background: #d6ffe4;
  color: #008a3e;
}
.btn-reject {
  background: #ffd6d6;
  color: #c40000;
}
.btn-cancel {
  background: #eeeeee;
  color: #666;
}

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
  background-color: #4c67eb;
  color: white;
}

.page-btn:hover:not(.active):not(.disabled) {
  background-color: #e0e7ff;
  color: #4c67eb;
}

.page-btn.disabled {
  cursor: default;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 16px;
  width: 400px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
}

.not-found-wrapper {
  margin: 50px 0;
}

.custom-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6); /* Darker background like the image */
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1050;
}

/* Modal Card */
.custom-modal-content {
  background: white;
  width: 90%;
  max-width: 350px; /* Narrow card like the image */
  padding: 60px 30px 30px 30px; /* Top padding creates space for the text below the icon */
  border-radius: 20px;
  position: relative; /* Crucial for positioning the icon */
  text-align: center;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  overflow: visible; /* Crucial: lets the icon hang outside the box */
}

/* Floating Red Icon */
.modal-icon-wrapper {
  width: 80px;
  height: 80px;
  background-color: #e63946; /* Red color */
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  position: absolute;
  top: -40px; /* Moves it up by half its height */
  left: 50%;
  transform: translateX(-50%); /* Centers it horizontally */
  /* box-shadow: 0 4px 10px rgba(230, 57, 70, 0.3); */
  color: white;
  font-size: 40px;
}

/* Typography */
.modal-title {
  font-weight: 800;
  font-size: 28px;
  color: #333;
  margin-bottom: 15px;
}

.modal-description {
  font-size: 16px;
  color: #666;
  line-height: 1.5;
  margin-bottom: 25px;
}

/* Action Button */
.btn-modal-action {
  background-color: #e63946;
  color: white;
  border: none;
  border-radius: 10px;
  padding: 12px 40px;
  font-weight: 700;
  text-transform: uppercase;
  font-size: 14px;
  height: 45px;
  width: 280px;
  /* box-shadow: 0 4px 6px rgba(230, 57, 70, 0.2); */
  transition: transform 0.2s, background-color 0.2s;
}

.btn-modal-action:hover {
  background-color: #d62839;
  transform: translateY(-2px);
}

.btn-modal-action:active {
  transform: translateY(0);
}

/* Animation */
.animate-pop {
  animation: popIn 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

@keyframes popIn {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

.reservation-row:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 15px rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease-in-out;
}

.date-scroll-box {
  max-height: 180px;
  overflow-y: auto;
}
.last-border-0:last-child {
  border-bottom: none !important;
}

.btn-primary {
  background-color: #4c67eb;
  border-color: #4c67eb;
}

.btn-primary:hover {
  background-color: #3b52c0 !important;
  border-color: #3b52c0 !important;
}

/* Form Styles for Edit Modal */
.form-label {
  font-size: 14px;
  color: #626067;
  margin-bottom: 4px;
}
.form-control,
.form-select {
  font-size: 15px;
  border-radius: 8px;
  color: #626067;
}
.form-control:focus,
.input-active {
  border-color: #4c67eb !important;
  box-shadow: 0 0 0 3px rgba(76, 103, 235, 0.1);
}
.custom-scroll {
  resize: none;
}
.custom-scroll::-webkit-scrollbar {
  width: 6px;
}
.custom-scroll::-webkit-scrollbar-thumb {
  background-color: #ddd;
  border-radius: 10px;
}
.custom-popup {
  position: absolute;
  top: 105%;
  left: 0;
  z-index: 1000;
  border: 1px solid #eee;
}
.popup-item {
  cursor: pointer;
  border-radius: 6px;
  background-color: #f8f9fa;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}
.popup-item:hover {
  background-color: #e2e6ea;
}
.popup-item.active {
  background-color: #4c67eb;
  color: white;
}
.popup-item.day {
  width: 30px;
  height: 30px;
}
.popup-item.month {
  width: 55px;
  height: 30px;
}
.list-scroll {
  max-height: 134px;
  overflow-y: auto;
}
.list-item {
  width: 100%;
  padding: 8px 12px;
  border-radius: 0;
  background-color: transparent;
  justify-content: flex-start;
}

/* Modal Animation */
.modal-slide-enter-active,
.modal-slide-leave-active {
  transition: opacity 0.3s ease;
}

.modal-slide-enter-from,
.modal-slide-leave-to {
  opacity: 0;
}

.modal-slide-enter-active .modal-content {
  animation: slide-up 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.modal-slide-leave-active .modal-content {
  animation: slide-down 0.3s ease-in;
}

@keyframes slide-up {
  0% {
    transform: translateY(100%);
    opacity: 0;
  }
  100% {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes slide-down {
  0% {
    transform: translateY(0);
    opacity: 1;
  }
  100% {
    transform: translateY(100%);
    opacity: 0;
  }
}
</style>
