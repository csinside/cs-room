<template>
  <div class="page-container pt-5">
    <div class="status-summary-cards">
      <div
        class="card-wrapper card-item"
        :class="{ dimmed: currentFilter !== 'all' }"
        @click="setFilter('all')"
      >
        <img
          src="../assets/total_reservation.png"
          alt="icon"
          class="size-cards"
        />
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

      <div class="d-flex align-items-center gap-3">
        <div class="position-relative d-flex align-items-center">
          <i
            class="fas fa-search position-absolute text-muted"
            style="left: 15px"
          ></i>
          <input
            v-model="searchQuery"
            type="text"
            class="form-control bg-white border shadow-sm"
            placeholder="Search by title, room or email..."
            style="
              border-radius: 10px;
              padding: 10px 35px 10px 40px; /* เพิ่ม padding ขวาเป็น 35px กันตัวอักษรทับกากบาท */
              font-size: 15px;
              min-width: 250px;
              height: 100%;
            "
          />
          <i
            v-if="searchQuery"
            class="fas fa-times position-absolute text-muted"
            style="right: 15px; cursor: pointer"
            @click="searchQuery = ''"
          ></i>
        </div>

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
              height: 100%;
            "
          >
            {{ roomTypeLabels[selectedRoomType] }}
            <i class="fas fa-chevron-down ms-2" style="font-size: 0.8em"></i>
          </button>

          <ul
            class="dropdown-menu shadow-lg border-0 rounded-4 p-2 animate-slide"
          >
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
          <template v-if="item.canAction">
            <button class="btn btn-approve" @click.stop="handleApprove(item)">
              Approve
            </button>
            <button class="btn btn-reject" @click.stop="handleReject(item)">
              Reject
            </button>
          </template>
          <template
            v-else-if="
              user_role === 'admin' &&
              !adminEmail.includes(item.email) &&
              (item.filterCategory === 'Approve' ||
                item.filterCategory === 'Rejected')
            "
          >
            <button class="btn btn-undo" @click.stop="handleUndo(item)">
              Undo
            </button>
          </template>
          <template v-else-if="item.filterCategory === 'Pending'">
            <span class="text-secondary fw-medium" style="font-size: 14px">
              <i class="fas fa-clock me-1"></i> Waiting
            </span>
          </template>
        </div>

        <!-- <div v-if="item.to_professor && item.to_professor !== '-'" class="mb-3">
          <label
            class="fw-bold text-uppercase d-block mb-1"
            style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
            >Professor</label
          >
          <div class="text-secondary" style="font-size: 15px">
            {{ item.to_professor }}
          </div>
        </div> -->
      </div>
    </div>

    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- POP UP - Room detail modal -->
    <transition name="modal-slide">
      <div
        v-if="showActionModal"
        class="modal-overlay"
        @click.self="closeActionModal"
      >
        <div
          class="modal-content border-0 p-4"
          style="border-radius: 24px; width: 480px"
        >
          <h4
            class="fw-bold text-center mb-1"
            :style="{ color: modalHeaderColor }"
            :class="modalHeaderClass"
          >
            {{ modalTitle }}
          </h4>

          <p
            class="text-center text-secondary small mb-3 mt-2 pb-1"
            style="font-size: 16px"
          >
            Please review your reservation details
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
                {{ form.title }}
              </div>
            </div>
            <div class="mb-3">
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Purpose</label
              >
              <div
                class="text-secondary custom-scroll"
                style="
                  font-size: 15px;
                  line-height: 1.5;
                  max-height: 100px;
                  overflow-y: auto;
                  word-wrap: break-word;
                "
              >
                {{ form.purpose }}
              </div>
            </div>
            <div
              v-if="form.to_professor && form.to_professor !== '-'"
              class="mb-3"
            >
              <label
                class="fw-bold text-uppercase d-block mb-1"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >Professor</label
              >
              <div class="text-secondary" style="font-size: 15px">
                {{ form.to_professor }}
              </div>
            </div>

            <hr class="text-black-50 opacity-20 my-4" />

            <div class="row g-3">
              <div :class="[form.frequency === 'Daily' ? 'col-4' : 'col-6']">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Frequency</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ form.frequency }} for {{ form.every }} {{ unitLabel }}
                </div>
              </div>
              <div v-if="form.frequency !== 'Daily'" class="col-6">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                >
                  {{
                    form.frequency === "Weekly"
                      ? "Each Day"
                      : form.frequency === "Monthly"
                        ? "Each Date"
                        : "Each Month"
                  }}
                </label>
                <div
                  class="text-secondary fw-medium text-break"
                  style="font-size: 15px; line-height: 1.4"
                >
                  {{
                    form.condition
                      ? formattedConditionText
                      : form.frequency === "Weekly"
                        ? selectedDaysText
                        : form.frequency === "Monthly"
                          ? monthText
                          : selectedMonthsText
                  }}
                </div>
              </div>
              <div :class="[form.frequency === 'Daily' ? 'col-4' : 'col-6']">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Start Date</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ formattedStartDate }}
                </div>
              </div>
              <div :class="[form.frequency === 'Daily' ? 'col-4' : 'col-6']">
                <label
                  class="fw-bold text-uppercase d-block mb-1"
                  style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
                  >Time</label
                >
                <div class="text-secondary fw-medium" style="font-size: 15px">
                  {{ form.start_time }} — {{ form.end_time }}
                </div>
              </div>
            </div>

            <div v-if="previewData && previewData.length > 1" class="mt-4">
              <label
                class="fw-bold text-uppercase d-block mb-2"
                style="font-size: 13px; letter-spacing: 0.5px; color: #acacac"
              >
                {{ previewData.length }} Requested Dates
              </label>
              <div
                class="bg-white border rounded-3 p-3 pt-1 pb-1 custom-scroll"
                style="max-height: 131px; overflow-y: auto"
              >
                <div
                  v-for="(req, index) in previewData"
                  :key="index"
                  class="py-1 text-secondary border-bottom last-border-0"
                  style="font-size: 15px"
                >
                  <i
                    class="fas fa-calendar-alt me-2"
                    style="color: #626067"
                  ></i>
                  {{ formatDate(req.date) }}
                </div>
              </div>
            </div>
          </div>

          <div v-if="currentAction === 'reject'" class="mb-4">
            <label
              class="fw-bold d-block mb-2"
              style="font-size: 16px; color: #626067"
              >Reason for Rejection
              <span
                v-if="rejectReasonError"
                class="text-danger small"
                style="font-size: 15px"
                >* Required</span
              ></label
            >
            <textarea
              v-model="rejectReason"
              :class="[
                'form-control bg-light custom-scroll text-muted',
                rejectReasonError ? 'border border-danger' : 'border-0',
              ]"
              rows="3"
              placeholder="Please enter the reason for rejecting this request..."
              @input="rejectReasonError = false"
            ></textarea>
          </div>

          <div class="d-flex gap-3">
            <!-- Cancel Button (for actions) -->
            <button
              v-if="currentAction !== 'view'"
              @click="closeActionModal"
              class="btn btn-light text-secondary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Cancel
            </button>

            <!-- Action Buttons -->
            <button
              v-if="currentAction === 'approve'"
              @click="confirmAction"
              class="btn btn-con-approve fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Approve
            </button>
            <button
              v-if="currentAction === 'reject'"
              @click="confirmAction"
              class="btn btn-danger fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Reject
            </button>
            <button
              v-if="currentAction === 'undo'"
              @click="confirmAction"
              class="btn btn-primary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Undo
              {{
                selectedItem?.filterCategory === "Approve"
                  ? "Approve"
                  : "Reject"
              }}
            </button>

            <!-- Close Button (for view) -->
            <button
              v-if="currentAction === 'view'"
              @click="closeActionModal"
              class="btn btn-primary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </transition>

    <LoadingScreen
      :isLoading="isSendingData"
      message="Confirming Action . . ."
      mode="spin"
      speed="4s"
    />

    <PopUpAlert
      :visible="showDetailModal"
      title="REJECTED!"
      :message="detailReason"
      icon="fas fa-times"
      @close="closeDetailModal"
    />

    <PopUpAlert
      :visible="showErrorModal"
      title="UPDATE CONFLICT"
      :message="errorMessage"
      icon="fas fa-exclamation-triangle"
      iconWrapperClass="warning-bg"
      closeButtonClass="btn-warning-action"
      @close="closeErrorModal"
    />

    <div class="pagination" v-if="paginatedData.length > 0">
      <button
        @click="currentPage--"
        :disabled="currentPage === 1"
        class="page-nav"
      >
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
import Cookies from "js-cookie";

import allRoom from "@/moc-data/all_room.json";
import allUser from "@/moc-data/user_request.json";
import LoadingScreen from "@/components/Loading_screen.vue";
import PopUpAlert from "@/components/pop_up_alert.vue";
const isSendingData = ref(false);

// State
const adminEmail = ["admin1-CSRoom@cmu.ac.th", "admin2-CSRoom@cmu.ac.th"];

const requests = ref([]);
const rooms = ref(allRoom);
const users = ref(allUser);

// Filters & Pagination
const currentFilter = ref("all");
const selectedRoomType = ref("all");
const currentPage = ref(1);
const searchQuery = ref("");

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
    if (user_role === "professor") {
      const response = await api.get("/professor/request_list");
      requests.value = response.data;
    } else {
      const response = await api.get("/admin/request_list");
      requests.value = response.data;
    }
  } catch (error) {
    console.error("Failed to load reservations:", error);
  }

  try {
    const response = await api.get("/room");
    rooms.value = response.data;
  } catch (error) {
    console.error("Failed to load rooms:", error);
  }
};
// Transform Data
const allReservations = computed(() => {
  let sourceRequests = [...requests.value];

  // Filter out requests made by the admin if the current user is an admin
  if (user_role === "admin") {
    const adminMail = Cookies.get("cmu_email"); // Assuming the admin's email is stored in a cookie named "cmu_email"
    console.log(Cookies);
    console.log("Admin Email:", adminMail);
    if (adminMail) {
      sourceRequests = sourceRequests.filter(
        (req) => req.request_by !== adminMail,
      );
      // sourceRequests = sourceRequests.filter((req) => req.request_by === adminMail);
      console.log("Filtered Requests for Admin:", sourceRequests);
    }
  }

  const sortedRequests = sourceRequests.sort((a, b) => {
    const getPriority = (req) => {
      const p = (req.professor_approved || "").toLowerCase();
      const a = (req.admin_approved || "pending").toLowerCase();

      if (p === "pending") return 0; // Pending Professor & Admin
      if (p === "rejected") return 4; // Rejected by Professor
      if (a === "rejected") return 3; // Rejected by Admin
      if (a === "pending") return 1; // Pending Admin
      if (a === "approved") return 2; // Approved

      return 5;
    };

    const priorityA = getPriority(a);
    const priorityB = getPriority(b);

    if (priorityA !== priorityB) return priorityA - priorityB;

    const dateA = new Date(a.date);
    const dateB = new Date(b.date);
    if (dateA.getTime() !== dateB.getTime()) return dateB - dateA;

    return (b.start_time || "").localeCompare(a.start_time || "");
  });
  console.log(sortedRequests);

  return sortedRequests.map((req) => {
    // Room Type
    const room = rooms.value.find((r) => r.room_name === req.room_name);
    const roomType = room ? room.type : "Unknown";

    // Floor
    let floor = "";
    if (req.room_name && req.room_name.length >= 4) {
      // const floorDigit = req.room_name[3];
      const match = req.room_name.match(/\d/);
      const floorDigit = match ? match[0] : null;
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

    const p = req.professor_approved
      ? req.professor_approved.toLowerCase()
      : "pending";
    const a = req.admin_approved ? req.admin_approved.toLowerCase() : "pending";

    console.log(`Request ID ${req.request_id}: Professor - ${p}, Admin - ${a}`);

    if (user_role == "professor") {
      if (p === "pending") {
        status = "Pending Professor's Approval";
        statusClass = "pending";
        filterCategory = "Pending";
      } else if (p === "approved") {
        status = "Approved";
        statusClass = "approve";
        filterCategory = "Approve";
      } else if (p === "rejected") {
        status = "Reject";
        statusClass = "rejected";
        filterCategory = "Rejected";
      }
    } else if (user_role == "admin") {
      if (p === "approved" && a === "pending") {
        status = "Pending Admin's Approval";
        statusClass = "pending";
        filterCategory = "Pending";
      } else if (p === "approved" && a === "approved") {
        status = "Approve";
        statusClass = "approve";
        filterCategory = "Approve";
      } else if (p === "approved" && a === "rejected") {
        status = "Reject";
        statusClass = "rejected";
        filterCategory = "Rejected";
      }
    }
    let canAction = false;
    if (user_role === "professor" && p === "pending") {
      canAction = true;
    } else if (user_role === "admin" && a === "pending") {
      if (p === "approved") {
        canAction = true;
      }
    }
    // Email (request_by)
    const email =
      users.value.succeeded_requests &&
      users.value.succeeded_requests.length > 0
        ? users.value.succeeded_requests[0].request_by
        : "Unknown";

    return {
      id: req.request_id,
      title: req.title,
      canAction: canAction,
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
const showActionModal = ref(false);
const currentAction = ref(""); // 'approve', 'reject', 'undo', 'view'
const detailReason = ref("");
const rejectReason = ref("");
const rejectReasonError = ref(false);
const selectedItem = ref(null);
const selected_room_name = ref("");
const isDeleteMode = ref(false);
const showErrorModal = ref(false);
const errorMessage = ref("");
const previewData = ref([]);
//const user_role = localStorage.getItem("userRole").toLowerCase();
const user_role = Cookies.get("userRole").toLowerCase();

const form = ref({
  frequency: "",
  every: 1,
  days_of_the_weeks: [],
  days_of_the_months: [],
  month: [],
  condition: "",
  // to_professor: "",
});

const formattedStartDate = computed(() => {
  if (!form.value.date) return "";
  const dateObj = new Date(form.value.date);
  return dateObj.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
});

const formatDate = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
};

// Computed properties for Modal UI
const modalTitle = computed(() => {
  switch (currentAction.value) {
    case "approve":
      return `Approve Reservation for ${selected_room_name.value}`;
    case "reject":
      return `Reject Reservation for ${selected_room_name.value}`;
    case "undo":
      return `Undo Reservation for ${selected_room_name.value}`;
    case "view":
      return `Reservation Detail for ${selected_room_name.value}`;
    default:
      return "";
  }
});

const modalHeaderClass = computed(() => {
  switch (currentAction.value) {
    case "reject":
      return "text-danger";
    default:
      return "";
  }
});

const modalHeaderColor = computed(() => {
  switch (currentAction.value) {
    // case "approve": return "#4c67eb";
    // case "undo": return "#f36f45";
    // case "view": return "#4c67eb";
    case "reject":
      return ""; // handled by class
    default:
      return "#4c67eb";
  }
});

const populateDetails = (item) => {
  isDeleteMode.value = false;
  selected_room_name.value = item.room_name;

  form.value = {
    title: item.title,
    purpose: item.purpose || "-",
    //user_role: localStorage.getItem("userRole"),
    user_role: Cookies.get("userRole"),
    to_professor: item.to_professor || "-",
    frequency: item.frequency || "Daily",
    every: item.every || 1,
    date: item.rawDate,
    start_time: item.start_time,
    end_time: item.end_time,
    days_of_the_weeks: item.days_of_the_weeks || [-1, 0, 0, 0, 0, 0, 0, 0],
    days_of_the_months: item.days_of_the_months || [-1, ...Array(31).fill(0)],
    month: item.months || [-1, ...Array(12).fill(0)],
    condition: "",
  };

  if (item.is_multiple_request && item.multiple_request_details) {
    previewData.value = item.multiple_request_details.all_date.map((d) => ({
      date: d,
    }));
    if (item.multiple_request_details.frequency) {
      const freq = item.multiple_request_details.frequency;
      form.value.frequency = freq.charAt(0).toUpperCase() + freq.slice(1);
    }
    if (item.multiple_request_details.every)
      form.value.every = item.multiple_request_details.every;
    if (item.multiple_request_details.days_of_the_weeks)
      form.value.days_of_the_weeks =
        item.multiple_request_details.days_of_the_weeks;
    if (item.multiple_request_details.days_of_the_months)
      form.value.days_of_the_months =
        item.multiple_request_details.days_of_the_months;
    if (item.multiple_request_details.months)
      form.value.month = item.multiple_request_details.months;
    if (item.multiple_request_details.condition)
      form.value.condition = item.multiple_request_details.condition;
  } else {
    previewData.value = [{ date: item.rawDate }];
  }
};

const openActionModal = (item, action) => {
  selectedItem.value = item;
  currentAction.value = action;
  populateDetails(item);
  if (action === "reject") {
    rejectReason.value = "";
    rejectReasonError.value = false;
  }
  showActionModal.value = true;
};

const closeActionModal = () => {
  showActionModal.value = false;
  selectedItem.value = null;
  currentAction.value = "";
};

const closeErrorModal = () => {
  showErrorModal.value = false;
  window.location.reload();
};

// Handlers
const handleApprove = (item) => openActionModal(item, "approve");
const handleReject = (item) => openActionModal(item, "reject");
const handleUndo = (item) => openActionModal(item, "undo");
const openDetailModal = (item) => openActionModal(item, "view");

const confirmAction = async () => {
  try {
    if (currentAction.value === "approve") {
      isSendingData.value = true;
      showActionModal.value = false;
      const endpoint =
        user_role === "professor" ? "/professor/approved" : "/admin/approved";
      await api.post(
        endpoint,
        {
          request_id: [selectedItem.value.id],
          comment: { reason: "" },
        },
        { params: { action: "Approved" } },
      );
    } else if (currentAction.value === "reject") {
      if (!rejectReason.value.trim()) {
        rejectReasonError.value = true;
        return;
      }
      isSendingData.value = true;
      showActionModal.value = false;
      const endpoint =
        user_role === "professor" ? "/professor/approved" : "/admin/approved";
      await api.post(
        endpoint,
        {
          request_id: [selectedItem.value.id],
          comment: { reason: rejectReason.value },
        },
        { params: { action: "Rejected" } },
      );
    } else if (currentAction.value === "undo") {
      isSendingData.value = true;
      showActionModal.value = false;
      await api.post(
        "/admin/approved",
        {
          request_id: [selectedItem.value.id],
          comment: { reason: "" },
        },
        { params: { action: "Cancel" } },
      );
    }

    await fetchRequests();
    isSendingData.value = false;
    closeActionModal();
  } catch (error) {
    if (error.response && error.response.status === 409) {
      errorMessage.value = error.response.data.detail;
      showErrorModal.value = true;
    } else {
      errorMessage.value =
        "An error occurred while communicating with the server.";
      showErrorModal.value = true;
    }
  } finally {
    isSendingData.value = false;
    showActionModal.value = false;
  }
};

// Read-Only Detail Modal (For checking reject reasons)
// const openDetailModal = (item) => {
//   console.log("Opening detail modal for item:", item);
//   if (item.filterCategory === "Rejected") {
//     detailReason.value = item.reason || "No specific reason provided.";
//     showDetailModal.value = true; // Note: This refers to the small red modal for rejected reason, distinct from the main action modal
//   }
// };

const showDetailModal = ref(false); // Kept for the small red modal if needed, though openDetailModal above overrides it for the main view.
// If the user wants to see the rejection reason in a separate modal, that logic might need adjustment,
// but based on the request, we are unifying the main action modals.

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
  const query = searchQuery.value.trim().toLowerCase();

  return allReservations.value.filter((item) => {
    // 1. เช็ค Filter หมวดหมู่ (Pending, Approve, Rejected)
    const statusMatch =
      currentFilter.value === "all" ||
      item.filterCategory === currentFilter.value;

    // 2. เช็ค Filter ประเภทห้อง
    const typeMatch =
      selectedRoomType.value === "all" ||
      item.room_type === selectedRoomType.value;

    // 3. เช็คคำค้นหา (Search)
    const searchMatch =
      !query ||
      item.title.toLowerCase().includes(query) ||
      item.room_name.toLowerCase().includes(query) ||
      item.email.toLowerCase().includes(query);

    return statusMatch && typeMatch && searchMatch;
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

const totalPages = computed(() =>
  Math.ceil(filteredReservations.value.length / 5),
);

const displayedPages = computed(() => {
  const total = totalPages.value;
  const current = currentPage.value;

  if (total <= 7) {
    return Array.from({ length: total }, (_, i) => i + 1);
  }

  const pages = [];
  pages.push(1);

  if (current > 4) {
    pages.push("...");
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
    pages.push("...");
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

const formattedConditionText = computed(() => {
  if (!form.value.condition) return "";

  const condition = form.value.condition;
  const frequency = form.value.frequency;

  let match;

  switch (frequency) {
    case "Weekly":
      match = condition.match(/^Select (.*) of each week$/);
      if (match && match[1]) {
        return match[1].replace(/[\[\]]/g, "").trim();
      }
      break;
    case "Monthly":
      match = condition.match(/^Select day (.*) of each month$/);
      if (match && match[1]) {
        return match[1].replace(/[\[\]]/g, "").trim();
      }
      break;
    case "Yearly":
      match = condition.match(/^Select (.*) of each year$/);
      if (match && match[1]) {
        const content = match[1].replace(/[\[\]]/g, "").trim();
        if (/^[\d, ]+$/.test(content)) {
          const monthIndices = content
            .split(",")
            .map((n) => parseInt(n.trim(), 10));
          return monthIndices.map((i) => months[i - 1]).join(", ");
        }
        return content;
      }
      break;
  }
  return condition;
});

const unitLabel = computed(() => {
  const map = {
    Daily: "days",
    Weekly: "weeks",
    Monthly: "months",
    Yearly: "years",
  };
  const unit = map[form.value.frequency] || "units";
  return form.value.every > 1 ? unit : unit.slice(0, -1);
});

const selectedDaysText = computed(() => {
  if (!form.value.days_of_the_weeks) return "";
  const fullDays = [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
  ];
  const selected = [];
  for (let i = 1; i <= 7; i++) {
    if (form.value.days_of_the_weeks[i] === 1) selected.push(fullDays[i - 1]);
  }
  return selected.length ? selected.join(", ") : "None";
});

const monthText = computed(() => {
  if (!form.value.days_of_the_months) return "";
  const dates = form.value.days_of_the_months
    .map((val, index) => (val === 1 ? index : null))
    .filter((val) => val !== null);
  return dates.length ? dates.join(", ") : "None";
});

const selectedMonthsText = computed(() => {
  if (!form.value.month) return "";
  const selected = [];
  for (let i = 1; i <= 12; i++) {
    if (form.value.month[i] === 1) selected.push(months[i - 1]);
  }
  return selected.length ? selected.join(", ") : "None";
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
  min-height: calc(100vh - 70px);
  overflow: hidden;
  background-color: #f5f5f5;
  padding-top: 65px;
  padding-left: 20px;
  padding-right: 20px;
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
  transition:
    transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1),
    opacity 0.3s ease;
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
  min-width: 0;
}
.col-status {
  flex: 1.5;
  text-align: center;
  min-width: 0;
}
.col-actions {
  flex: 0.9;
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
  display: inline-block;
  max-width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  vertical-align: middle;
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
.btn-undo,
.btn-cancel {
  width: 75px;
  padding: 6px 0;
  transition: all 0.2s ease;
}

.btn-approve:hover,
.btn-reject:hover,
.btn-undo:hover,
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
.btn-undo {
  background: #eeeeee;
  color: #666;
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

.btn-con-approve {
  background-color: #55c02b;
  border-color: #55c02b;
  color: white;
}

.btn-con-approve:hover {
  background-color: #46a322 !important;
  border-color: #46a322 !important;
  color: white;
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

@media (min-width: 992px) {
  .page-container {
    padding-left: 110px;
    padding-right: 110px;
  }
}
</style>
