<template>
  <div class="page-container pt-5">
    <div class="status-summary-cards">
      <!-- <li v-for="room in allRoom" :key="room.id">
        {{ room.room_name }}
        <span class="badge bg-primary">{{ room.room_name }}</span>
      </li> -->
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
    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- header Recent Reservation -->
    <div class="recent-header">
      <h2 class="recent">Recent Reservation</h2>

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
            placeholder="Search by title or room name"
            style="
              border-radius: 10px;
              padding: 10px 35px 10px 40px;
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
    <!-- <div class="col-username">
          <div class="date">{{ item.email }}</div>
        </div> -->
    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- Each card of reservation -->
    <div class="reservation-list" v-if="paginatedData.length > 0">
      <div
        v-for="item in paginatedData"
        :key="item.id"
        class="reservation-row position-relative"
        @click="openConfirmModal(item)"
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
        <div class="col-request-size">
          <span class="status-tag request-gray">
            ●
            {{
              item.is_multiple_request
                ? item.multiple_request_details.all_date.length
                : 1
            }}
            {{
              item.is_multiple_request &&
              item.multiple_request_details.all_date.length > 1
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
            <button class="btn btn-edit" @click.stop="openEditModal(item)">
              Edit
            </button>
            <button class="btn btn-cancel" @click.stop="handleCancel(item)">
              Cancel
            </button>
          </template>
          <template v-else-if="item.filterCategory === 'Approve'">
            <button class="btn btn-cancel" @click.stop="handleCancel(item)">
              Cancel
            </button>
          </template>
          <template v-else-if="item.filterCategory === 'Rejected'">
            <button
              class="btn btn-detail"
              @click.stop="openDetailModal(item.reason)"
            >
              Detail
            </button>
          </template>
        </div>
      </div>
    </div>

    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- POP UP - Room detail modal -->
    <transition name="modal-slide">
      <div
        v-if="showConfirmModal"
        class="modal-overlay"
        @click.self="showConfirmModal = false"
      >
        <div
          class="modal-content border-0 p-4"
          style="border-radius: 24px; width: 480px"
        >
          <h4 class="fw-bold text-center mb-1" style="color: #4c67eb">
            {{
              isDeleteMode ? "Cancel Reservation for" : "Reservation Detail for"
            }}
            {{ selected_room_name }}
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
            <div v-if="form.user_role === 'user'" class="mb-3">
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
          <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
          <!-- BUTTON - detail, delete  -->
          <div v-if="isDeleteMode" class="d-flex gap-3">
            <button
              @click="showConfirmModal = false"
              class="btn btn-light text-secondary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Cancel
            </button>
            <button
              @click="confirmDelete"
              class="btn btn-danger fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Widhdraw
            </button>
          </div>
          <div v-else class="d-flex justify-content-center">
            <button
              @click="showConfirmModal = false"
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
      message="Sending data . . ."
      mode="spin"
      speed="4s"
    />
    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- POP UP - Edit Reservation-->
    <transition name="modal-slide">
      <div
        v-if="showEditModal"
        class="modal-overlay"
        @click.self="showEditModal = false"
      >
        <div
          class="modal-content border-0 p-4"
          style="
            border-radius: 24px;
            width: 500px;
            max-height: 90vh;
            overflow-y: auto;
          "
        >
          <h4 class="fw-bold text-center mb-3" style="color: #4c67eb">
            Edit Reservation for {{ selected_room_name }}
          </h4>

          <div class="mb-2">
            <label class="form-label fw-semibold"
              >Title
              <span v-if="errors.title" class="text-danger small">{{
                errors.title
              }}</span></label
            >
            <input
              v-model="form.title"
              type="text"
              :class="[
                'form-control bg-light py-2',
                errors.title ? 'border border-danger' : 'border-0',
              ]"
              placeholder="e.g. lecture for 204212"
              @input="errors.title = ''"
            />
          </div>

          <div class="mb-2">
            <label class="form-label fw-semibold"
              >Purpose
              <span v-if="errors.purpose" class="text-danger small">{{
                errors.purpose
              }}</span></label
            >
            <textarea
              v-model="form.purpose"
              :class="[
                'form-control bg-light custom-scroll',
                errors.purpose ? 'border border-danger' : 'border-0',
              ]"
              rows="3"
              placeholder="Purpose of reservation"
              @input="errors.purpose = ''"
            ></textarea>
          </div>

          <div class="row g-2 mb-3">
            <div class="col-6">
              <label class="form-label fw-semibold">Frequency</label>
              <div class="position-relative">
                <button
                  @click.stop="togglePopup('frequency')"
                  :class="[
                    'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center border',
                    activePopup === 'frequency' ? 'input-active' : '',
                  ]"
                >
                  <span>{{ form.frequency }}</span>
                  <i class="fas fa-chevron-down small"></i>
                </button>
                <div
                  v-if="activePopup === 'frequency'"
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden w-100"
                >
                  <div class="list-scroll custom-scroll">
                    <div
                      v-for="freq in frequencyOptions"
                      :key="freq"
                      @click.stop="selectFrequency(freq)"
                      :class="[
                        'popup-item list-item',
                        form.frequency === freq ? 'active' : '',
                      ]"
                    >
                      {{ freq }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="col-6">
              <label class="form-label fw-semibold">For</label>
              <div
                class="d-flex align-items-center bg-light rounded-3 px-2 py-1"
              >
                <input
                  v-model="form.every"
                  type="number"
                  min="1"
                  class="form-control bg-transparent border-0 shadow-none p-1 w-100"
                />
                <span class="text-muted small text-nowrap ms-2">{{
                  unitLabel
                }}</span>
              </div>
            </div>
          </div>

          <div v-if="isWeekly" class="mb-3">
            <label class="form-label fw-semibold"
              >Each Day
              <span v-if="errors.days_of_the_weeks" class="text-danger small">{{
                errors.days_of_the_weeks
              }}</span></label
            >
            <div class="d-flex justify-content-between gap-1">
              <button
                v-for="(day, index) in days"
                :key="day"
                @click="toggleDay(day)"
                type="button"
                :class="[
                  'btn btn-sm flex-fill rounded-2 border-0',
                  form.days_of_the_weeks[index + 1] === 1
                    ? 'btn-primary'
                    : 'bg-light text-muted',
                ]"
                style="font-size: 12px; padding: 8px 0"
              >
                {{ day }}
              </button>
            </div>
          </div>

          <div class="row g-2 mb-3">
            <div :class="[hasSecondColumn ? 'col-6' : 'col-12']">
              <label class="form-label fw-semibold">Start Date</label>
              <VDatePicker
                v-model="form.date"
                :min-date="minDate"
                :masks="{ input: 'DD MMM YYYY' }"
                color="blue"
              >
                <template #default="{ inputValue, inputEvents }">
                  <button
                    class="form-control bg-white border shadow-sm py-2 d-flex align-items-center gap-2 text-start"
                    v-on="inputEvents"
                  >
                    <i
                      class="fas fa-calendar-alt me-2"
                      style="color: #626067"
                    ></i>
                    <span style="color: #626067">{{
                      inputValue || "Select Date"
                    }}</span>
                  </button>
                </template>
              </VDatePicker>
            </div>

            <div
              v-if="form.frequency === 'Monthly'"
              class="col-6 position-relative"
            >
              <label class="form-label fw-semibold"
                >Each Date
                <span
                  v-if="errors.days_of_the_months"
                  class="text-danger small"
                  >{{ errors.days_of_the_months }}</span
                ></label
              >
              <button
                @click.stop="togglePopup('date')"
                :class="[
                  'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                  activePopup === 'date' ? 'input-active' : '',
                  errors.days_of_the_months ? 'border border-danger' : 'border',
                ]"
              >
                <span class="text-truncate">{{ monthText }}</span>
                <i class="fas fa-chevron-down small"></i>
              </button>
              <div
                v-if="activePopup === 'date'"
                class="custom-popup shadow rounded-3 p-3 bg-white"
                style="width: 240px; right: 0"
              >
                <div class="d-flex flex-wrap gap-1 justify-content-center">
                  <div
                    v-for="n in 31"
                    :key="n"
                    @click.stop="toggleDate(n)"
                    :class="[
                      'popup-item day',
                      form.days_of_the_months[n] === 1 ? 'active' : '',
                    ]"
                  >
                    {{ n }}
                  </div>
                </div>
                <div class="d-flex gap-2 mt-2">
                  <button
                    @click="clearSelection('date')"
                    class="btn btn-sm btn-light flex-fill"
                  >
                    Clear</button
                  ><button
                    @click="activePopup = null"
                    class="btn btn-sm btn-primary flex-fill"
                  >
                    Done
                  </button>
                </div>
              </div>
            </div>

            <div
              v-if="form.frequency === 'Yearly'"
              class="col-6 position-relative"
            >
              <label class="form-label fw-semibold"
                >Each Month
                <span v-if="errors.month" class="text-danger small">{{
                  errors.month
                }}</span></label
              >
              <button
                @click.stop="togglePopup('month')"
                :class="[
                  'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                  activePopup === 'month' ? 'input-active' : '',
                  errors.month ? 'border border-danger' : 'border',
                ]"
              >
                <span class="text-truncate">{{ yearText }}</span>
                <i class="fas fa-chevron-down small"></i>
              </button>
              <div
                v-if="activePopup === 'month'"
                class="custom-popup shadow rounded-3 p-3 bg-white"
                style="width: 240px; right: 0"
              >
                <div class="d-flex flex-wrap gap-2 justify-content-center">
                  <div
                    v-for="(m, index) in months"
                    :key="m"
                    @click.stop="toggleMonth(m)"
                    :class="[
                      'popup-item month',
                      form.month[index + 1] === 1 ? 'active' : '',
                    ]"
                  >
                    {{ m.substring(0, 3) }}
                  </div>
                </div>
                <div class="d-flex gap-2 mt-2">
                  <button
                    @click="clearSelection('month')"
                    class="btn btn-sm btn-light flex-fill"
                  >
                    Clear</button
                  ><button
                    @click="activePopup = null"
                    class="btn btn-sm btn-primary flex-fill"
                  >
                    Done
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div class="row g-2 mb-3">
            <div class="col-6">
              <label class="form-label fw-semibold">Start Time</label>
              <div class="position-relative">
                <button
                  @click.stop="togglePopup('start_time')"
                  class="form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center border"
                >
                  <span>{{ form.start_time }}</span
                  ><i class="fas fa-chevron-down small"></i>
                </button>
                <div
                  v-if="activePopup === 'start_time'"
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden w-100"
                >
                  <div class="list-scroll custom-scroll">
                    <div
                      v-for="time in timeSlots"
                      :key="time"
                      @click.stop="selectTime('start_time', time)"
                      :class="[
                        'popup-item list-item',
                        form.start_time === time ? 'active' : '',
                      ]"
                    >
                      {{ time }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="col-6">
              <label class="form-label fw-semibold">End Time</label>
              <div class="position-relative">
                <button
                  @click.stop="togglePopup('end_time')"
                  class="form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center border"
                >
                  <span>{{ form.end_time }}</span
                  ><i class="fas fa-chevron-down small"></i>
                </button>
                <div
                  v-if="activePopup === 'end_time'"
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden w-100"
                >
                  <div class="list-scroll custom-scroll">
                    <div
                      v-for="time in end_timeSlots"
                      :key="time"
                      @click.stop="selectTime('end_time', time)"
                      :class="[
                        'popup-item list-item',
                        form.end_time === time ? 'active' : '',
                      ]"
                    >
                      {{ time }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div v-if="errors.time" class="col-12 text-danger small mt-1">
              {{ errors.time }}
            </div>
          </div>

          <div v-if="form.user_role === 'user'" class="mb-3">
            <label class="form-label fw-semibold"
              >Professor
              <span v-if="errors.to_professor" class="text-danger small">{{
                errors.to_professor
              }}</span></label
            >
            <div class="position-relative">
              <div
                @click.stop
                :class="[
                  'form-control bg-white shadow-sm py-2 text-start d-flex align-items-center',
                  activePopup === 'professor' ? 'input-active' : '',
                  errors.to_professor ? 'border border-danger' : 'border',
                ]"
              >
                <i class="fas fa-user-tie me-2" style="color: #626067"></i>
                <input
                  type="text"
                  v-model="professorSearch"
                  @focus="handleProfessorFocus"
                  @input="onSearchInput"
                  class="border-0 w-100 p-0 text-truncate bg-transparent shadow-none"
                  style="outline: none; color: #626067"
                  placeholder="Select Professor"
                />
                <i
                  class="fas fa-chevron-down small ms-2"
                  style="cursor: pointer"
                  @click.stop="togglePopup('professor')"
                ></i>
              </div>
              <div
                v-if="activePopup === 'professor'"
                @click.stop
                class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden w-100"
              >
                <div class="list-scroll custom-scroll">
                  <div
                    v-for="prof in filteredProfessors"
                    :key="prof.email"
                    @click.stop="selectProfessor(prof)"
                    :class="[
                      'popup-item list-item',
                      form.to_professor === prof.email ? 'active' : '',
                    ]"
                  >
                    {{ prof.name }}
                  </div>
                  <div
                    v-if="filteredProfessors.length === 0"
                    class="p-2 text-muted text-center small"
                  >
                    No results found
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="d-flex gap-3 mt-4">
            <button
              @click="showEditModal = false"
              class="btn btn-light text-secondary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center"
              style="border-radius: 12px; font-size: 16px"
            >
              Cancel
            </button>
            <button
              @click="handleEditRequest"
              class="btn btn-primary fw-bold w-100 h-11 px-5 py-3 fw-bold shadow-sm d-flex align-items-center justify-content-center shadow-sm"
              style="border-radius: 12px; font-size: 16px"
            >
              Edit
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- POP UP - Rejected Reason -->
    <PopUpAlert
      :visible="showDetailModal"
      title="REJECTED!"
      :message="detailReason"
      icon="fas fa-times"
      @close="closeDetailModal"
    />

    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- Pagination -->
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

    <!-- NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: NOTE: -->
    <!-- Room not found -->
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
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import api from "@/services/api";
import Cookies from "js-cookie";
import { useAuth } from "@/services/useAuth";
import LoadingScreen from "@/components/Loading_screen.vue";
import PopUpAlert from "@/components/pop_up_alert.vue";
const isSendingData = ref(false);

import requestList from "@/moc-data/user_request_list.json";
import allRoom from "@/moc-data/all_room.json";
import allUser from "@/moc-data/user_request.json";

const activeProfessors = ref({});

//import adminRequest from '@/moc-data/admin_request.json';
//const requests = ref(requestList)
//const rooms = ref(allRoom)
//const users = ref(allUser)
//const failedRequests = ref(adminRequest.failed_to_be_created)

// Initialize with empty array so computed properties don't crash
const requests = ref([]);
const rooms = ref(allRoom);
const users = ref(allUser);
const adminRequest = ref([]);
const failedRequests = ref(adminRequest.failed_to_be_created);

// filter
const currentFilter = ref("all"); // กรองตามการ์ด (Status)
const selectedRoomType = ref("all"); // กรองตาม Dropdown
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
  //const role = localStorage.getItem("userRole");
  const role = Cookies.get("userRole");
  try {
    const response = await api.get("/users/my_request_list");
    requests.value = response.data;
  } catch (error) {
    console.error("Failed to load reservations:", error);
  }

  try {
    const response = await api.get("/room");
    rooms.value = response.data;
  } catch (error) {
    console.error("Failed to load rooms:", error);
  }

  //if(role === "teacher"){
  //  try {
  //    const response = await api.get("/professor/request_list");
  //    users.value = response.data;
  //  } catch (error) {
  //    console.error("Failed to load Prof. reservations:", error);
  //  }
  //}

  //if(role === "admin"){
  //  try {
  //    const response = await api.get("/admin/request_list");
  //    adminRequest.value = response.data;
  //    failedRequests.value = adminRequest.failed_to_be_created;
  //  } catch (error) {
  //    console.error("Failed to load Admin reservations:", error);
  //  }
  //}
};

const fetchActiveProfessors = async () => {
  try {
    const response = await api.get("/users/get_active_professor");
    activeProfessors.value = response.data;
  } catch (error) {
    console.error("Failed to load professorsList:", error);
  }
};

const handleCancel = (item) => {
  openConfirmModal(item);
  isDeleteMode.value = true;
  requestIdToDelete.value = item.id;
};

const confirmDelete = async () => {
  showConfirmModal.value = false;
  isSendingData.value = true;
  try {
    const response = await api.delete("/users/request_delete", {
      params: { request_id: requestIdToDelete.value },
    });
    await fetchRequests();
    isSendingData.value = false;
  } catch (error) {
    console.error("Failed to delete:", error);
    isSendingData.value = false;
    showConfirmModal.value = false;
  }
};

// Transform Data
const allReservations = computed(() => {
  const sortedRequests = [...requests.value].sort((a, b) => {
    const getPriority = (req) => {
      const p = req.professor_approved;
      const a = req.admin_approved;

      if (p === "Approved" && a === "Pending") return 1;
      if (p === "Pending" && a === "Pending") return 2;
      if (p === "Approved" && a === "Approved") return 3;
      if (p === "Rejected" || a === "Rejected") return 4;
      return 5;
    };

    const priorityA = getPriority(a);
    const priorityB = getPriority(b);

    if (priorityA !== priorityB) return priorityA - priorityB;

    const dateA = new Date(a.date);
    const dateB = new Date(b.date);
    if (dateA.getTime() !== dateB.getTime()) return dateA - dateB;

    return a.start_time.localeCompare(b.start_time);
  });

  return sortedRequests.map((req) => {
    // Room Type
    const room = rooms.value.find((r) => r.room_name === req.room_name);
    const roomType = room ? room.type : "Unknown";

    // Floor
    let floor = "";
    if (req.room_name && req.room_name.length >= 4) {
      const match = req.room_name.match(/\d/);
      const floorDigit = match ? match[0] : null;
      // const floorDigit = req.room_name[3];
      let name_floor = "th";
      if (floorDigit === "1") {
        name_floor = "st";
      } else if (floorDigit === "2") {
        name_floor = "nd";
      } else if (floorDigit === "3") {
        name_floor = "rd";
      }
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

    // Status Logic
    let status = "Pending";
    let statusClass = "pending";
    let filterCategory = "Pending";

    const p = req.professor_approved;
    const a = req.admin_approved;

    if (p === "Pending" && a === "Pending") {
      status = "Pending Professor's Approval";
      statusClass = "pending";
      filterCategory = "Pending";
    } else if (p === "Approved" && a === "Pending") {
      status = "Pending Admin's Approval";
      statusClass = "pending";
      filterCategory = "Pending";
    } else if (p === "Approved" && a === "Approved") {
      status = "Approval";
      statusClass = "approve";
      filterCategory = "Approve";
    } else if (p === "Rejected" || a === "Rejected") {
      status = "Reject";
      statusClass = "rejected";
      filterCategory = "Rejected";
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
      room_name: req.room_name,
      room_type: roomType,
      floor: floor,
      date: date,
      time: time,
      rawDate: req.date,
      email: email,
      professor_approved: status,
      admin_approved: statusClass,
      filterCategory: filterCategory,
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

const showConfirmModal = ref(false);
const form = ref({
  frequency: "",
  every: 1,
  days_of_the_weeks: [],
  days_of_the_months: [],
  month: [],
  condition: "",
});
const previewData = ref([]);
const showEditModal = ref(false);
const editingRequestId = ref(null);
const isDeleteMode = ref(false);
const requestIdToDelete = ref(null);
const selected_room_name = ref("");
const activePopup = ref(null);
const errors = ref({});
const professorSearch = ref("");
const justFocusedProfessor = ref(false);
const minDate = new Date();
minDate.setDate(minDate.getDate() + 3);

const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const months = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];
const frequencyOptions = ["Daily", "Weekly", "Monthly", "Yearly"];

const timeSlots = [];
for (let i = 7; i <= 21; i++) {
  timeSlots.push(`${i.toString().padStart(2, "0")}:00`);
  if (i < 21) timeSlots.push(`${i.toString().padStart(2, "0")}:30`);
}

const end_timeSlots = computed(() => {
  const startIndex = timeSlots.indexOf(form.value.start_time);
  if (startIndex === -1) return timeSlots;
  return timeSlots.slice(startIndex + 1);
});

const isWeekly = computed(() => form.value.frequency === "Weekly");
const hasSecondColumn = computed(() =>
  ["Monthly", "Yearly"].includes(form.value.frequency),
);

const filteredProfessors = computed(() => {
  const profArray = Object.entries(activeProfessors.value).map(
    ([email, name]) => ({
      email,
      name,
    }),
  );
  if (justFocusedProfessor.value) {
    return profArray;
  }
  if (!professorSearch.value) return profArray;
  return profArray.filter((p) =>
    p.name.toLowerCase().includes(professorSearch.value.toLowerCase()),
  );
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

const yearText = computed(() => {
  if (!form.value.month) return "Select...";
  const count = form.value.month.filter((v) => v === 1).length;
  return count ? count + " Selected" : "Select...";
});

const formattedStartDate = computed(() => {
  if (!form.value.date) return "";
  const d = new Date(form.value.date);
  return d.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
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

watch(
  () => form.value.to_professor,
  (newVal) => {
    if (newVal && activeProfessors.value[newVal]) {
      professorSearch.value = activeProfessors.value[newVal];
    } else {
      professorSearch.value = newVal;
    }
  },
);

const openConfirmModal = (item) => {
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

  showConfirmModal.value = true;
};

const openEditModal = (item) => {
  editingRequestId.value = item.id;
  selected_room_name.value = item.room_name;

  form.value = {
    title: item.title,
    purpose: item.purpose || "",
    //user_role: localStorage.getItem("userRole"),
    user_role: Cookies.get("userRole"),
    to_professor: item.to_professor || "",
    frequency: item.frequency || "Daily",
    every: item.every || 1,
    date: new Date(item.rawDate),
    start_time: item.start_time,
    end_time: item.end_time,
    days_of_the_weeks: item.days_of_the_weeks || [-1, 0, 0, 0, 0, 0, 0, 0],
    days_of_the_months: item.days_of_the_months || [-1, ...Array(31).fill(0)],
    month: item.months || [-1, ...Array(12).fill(0)],
    condition: "",
  };

  if (item.to_professor && activeProfessors.value[item.to_professor]) {
    professorSearch.value = activeProfessors.value[item.to_professor];
  } else {
    professorSearch.value = item.to_professor || "";
  }

  if (item.is_multiple_request && item.multiple_request_details) {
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
  }

  showEditModal.value = true;
  errors.value = {};
};

const togglePopup = (type) =>
  (activePopup.value = activePopup.value === type ? null : type);
const closePopups = () => {
  activePopup.value = null;
  justFocusedProfessor.value = false;
};
const selectFrequency = (freq) => {
  form.value.frequency = freq;
  activePopup.value = null;
};
const selectTime = (field, time) => {
  form.value[field] = time;
  activePopup.value = null;
  if (field === "start_time") {
    const startIdx = timeSlots.indexOf(time);
    const endIdx = timeSlots.indexOf(form.value.end_time);
    if (endIdx <= startIdx && startIdx + 1 < timeSlots.length)
      form.value.end_time = timeSlots[startIdx + 1];
  }
};
const selectProfessor = (prof) => {
  form.value.to_professor = prof.email;
  professorSearch.value = prof.name;
  activePopup.value = null;
  errors.value.to_professor = "";
  justFocusedProfessor.value = false;
};

const onSearchInput = () => {
  activePopup.value = "professor";
  justFocusedProfessor.value = false;

  const profArray = Object.entries(activeProfessors.value).map(
    ([email, name]) => ({
      email,
      name,
    }),
  );
  const isMatch = profArray.some(
    (p) =>
      p.name === professorSearch.value && p.email === form.value.to_professor,
  );
  if (!isMatch) {
    form.value.to_professor = "";
  }
};

const handleProfessorFocus = () => {
  activePopup.value = "professor";
  justFocusedProfessor.value = true;
};
const toggleDay = (day) => {
  const idx = days.indexOf(day) + 1;
  form.value.days_of_the_weeks[idx] =
    form.value.days_of_the_weeks[idx] === 1 ? 0 : 1;
};
const toggleDate = (n) => {
  form.value.days_of_the_months[n] =
    form.value.days_of_the_months[n] === 1 ? 0 : 1;
};
const toggleMonth = (m) => {
  const idx = months.indexOf(m) + 1;
  form.value.month[idx] = form.value.month[idx] === 1 ? 0 : 1;
};
const clearSelection = (type) => {
  if (type === "date")
    form.value.days_of_the_months = [-1, ...Array(31).fill(0)];
  if (type === "month") form.value.month = [-1, ...Array(12).fill(0)];
};

const validateForm = () => {
  errors.value = {};
  const f = form.value;
  if (!f.title.trim()) errors.value.title = "* Required";
  if (!f.purpose.trim()) errors.value.purpose = "* Required";
  if (f.user_role === "user" && !f.to_professor)
    errors.value.to_professor = "* Required";
  const freqMap = {
    Weekly: "days_of_the_weeks",
    Monthly: "days_of_the_months",
    Yearly: "month",
  };
  if (freqMap[f.frequency] && !f[freqMap[f.frequency]].includes(1))
    errors.value[freqMap[f.frequency]] = "* Required";
  if (f.start_time >= f.end_time)
    errors.value.time = "End time must be after start time";
  return !Object.keys(errors.value).length;
};

const handleEditRequest = async () => {
  showEditModal.value = false;
  isSendingData.value = true;
  if (!validateForm()) return;
  try {
    const payload = {
      title: form.value.title,
      propose: form.value.purpose,
      room_name: selected_room_name.value,
      date: new Date(form.value.date).toISOString().split("T")[0],
      start_time: form.value.start_time,
      end_time: form.value.end_time,
      frequency: form.value.frequency.toLowerCase(),
      every: form.value.every,
      days_of_the_weeks: form.value.days_of_the_weeks,
      days_of_the_months: form.value.days_of_the_months,
      months: form.value.month,
      to_professor: form.value.to_professor,
    };

    const previewRes = await api.post("/reservation/request_preview", payload, {
      //headers: { Authorization: `Bearer ${localStorage.getItem("user_token")}` },
      headers: { Authorization: `Bearer ${Cookies.get("user_token")}` },
    });
    if (previewRes.data.is_valid) {
      const confirmRes = await api.post(
        "/reservation/request_confirm",
        previewRes.data.succeeded_requests,
      );
      if (confirmRes.data.status === "Success") {
        await api.delete("/users/request_delete", {
          params: { request_id: editingRequestId.value },
        });
        showEditModal.value = false;
        fetchRequests();
      }
    } else {
      alert(
        `Room unavailable on: ${previewRes.data.failed_requests.join(", ")}`,
      );
    }
    isSendingData.value = false;
  } catch (error) {
    console.error(error);
    alert("Failed to update reservation.");
    isSendingData.value = false;
  }
};

const formatDate = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
};

// state count
const stats = computed(() => {
  const data = allReservations.value;
  return {
    total: data.length,
    pending: data.filter((item) => item.filterCategory === "Pending").length,
    approved: data.filter((item) => item.filterCategory === "Approve").length,
    rejected: data.filter((item) => item.filterCategory === "Rejected").length,
  };
});

// Logic การฟิลเตอร์ข้อมูล
const filteredReservations = computed(() => {
  const query = searchQuery.value.trim().toLowerCase();

  return allReservations.value.filter((item) => {
    // 1. กรองตามแท็บการ์ดด้านบน (All, Pending, Approve, Rejected)
    const statusMatch =
      currentFilter.value === "all" || item.filterCategory === currentFilter.value;
    
    // 2. กรองตามประเภทห้อง (Dropdown)
    const typeMatch =
      selectedRoomType.value === "all" || item.room_type === selectedRoomType.value;
    
    // 3. กรองตามคำค้นหา (ค้นหาจากชื่อหัวข้อ หรือ ชื่อห้อง)
    const searchMatch = !query || 
      (item.title && item.title.toLowerCase().includes(query)) ||
      (item.room_name && item.room_name.toLowerCase().includes(query));

    return statusMatch && typeMatch && searchMatch;
  });
});

// icon and color
const getRoomIcon = (type, status) => {
  let color = "blue";
  const s = status.toLowerCase();
  if (s === "pending") color = "yellow";
  else if (s === "approve") color = "green";
  else if (s === "rejected") color = "red";

  return new URL(`../assets/${type}-${color}.png`, import.meta.url).href;
};

// pagination design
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

// Modal Logic
const showDetailModal = ref(false);
const detailReason = ref("");

const openDetailModal = (item) => {
  detailReason.value = item || "No specific reason provided.";
  showDetailModal.value = true;
};

const closeDetailModal = () => {
  showDetailModal.value = false;
  detailReason.value = "";
};

onMounted(() => {
  fetchRequests();
  fetchActiveProfessors();
  document.addEventListener("click", closePopups);
});
onUnmounted(() => document.removeEventListener("click", closePopups));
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
  flex: 1.5;
}
.col-datetime {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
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
  /* font-weight: 600; */
}

.btn-edit {
  background: #d6e0ff;
  color: #4c67eb;
}
.btn-cancel {
  background: #ffd6d6;
  color: #c40000;
}
.btn-detail {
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

.btn-light:hover {
  background-color: #e2e6ea !important;
  border-color: #dae0e5 !important;
}

.btn-danger:hover {
  background-color: #bb2d3b !important;
  border-color: #b02a37 !important;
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
