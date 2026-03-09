<template>
  <div class="container-fluid p-4 p-md-5 bg-light min-vh-100 position-relative">
    <LoadingScreen
      :isLoading="isLoading"
      message="Loading Room Detail . . ."
      mode="spin"
      speed="4s"
    />
    <LoadingScreen
      :isLoading="isSendingData"
      message="Sending data . . ."
      mode="spin"
      speed="4s"
    />

    <div
      class="row justify-content-between align-items-start mb-10 gx-5 px-20"
      style="padding-top: 2rem"
    >
      <div class="col-lg-8 pt-18">
        <div class="position-relative" style="height: 430px; width: 100%">
          <div class="slider-wrapper">
            <div class="side-img left-img" @click="prevImage">
              <img
                v-if="!loadedImages[getImgIdAt(-1)]"
                :src="duckDot"
                class="position-absolute w-100 h-100"
                style="
                  object-fit: contain;
                  padding: 20px;
                  z-index: 2;
                  top: 0;
                  left: 0;
                "
              />
              <img
                :src="getImgAt(-1)"
                @load="onImageLoad(-1)"
                @error="(e) => onImageError(e, -1)"
                v-show="loadedImages[getImgIdAt(-1)]"
              />
            </div>

            <div class="main-img-container">
              <img
                v-if="!loadedImages[getImgIdAt(0)]"
                :src="duckDot"
                class="position-absolute w-100 h-100"
                style="
                  object-fit: contain;
                  padding: 50px;
                  z-index: 2;
                  top: 0;
                  left: 0;
                "
              />
              <img
                :src="getImgAt(0)"
                class="main-img shadow"
                @load="onImageLoad(0)"
                @error="(e) => onImageError(e, 0)"
                v-show="loadedImages[getImgIdAt(0)]"
              />

              <button @click="prevImage" class="nav-arrow left">
                <i class="fas fa-chevron-left"></i>
              </button>
              <button @click="nextImage" class="nav-arrow right">
                <i class="fas fa-chevron-right"></i>
              </button>
            </div>

            <div class="side-img right-img" @click="nextImage">
              <img
                v-if="!loadedImages[getImgIdAt(1)]"
                :src="duckDot"
                class="position-absolute w-100 h-100"
                style="
                  object-fit: contain;
                  padding: 20px;
                  z-index: 2;
                  top: 0;
                  left: 0;
                "
              />
              <img
                :src="getImgAt(1)"
                @load="onImageLoad(1)"
                @error="(e) => onImageError(e, 1)"
                v-show="loadedImages[getImgIdAt(1)]"
              />
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-4">
        <div class="d-flex flex-column align-items-center gap-3 mb-3">
          <h1
            class="fw-bold mb-0"
            style="color: #4c67eb; font-size: 2.8rem; text-align: center"
          >
            {{ room_name }}
          </h1>
          <div class="d-flex gap-2 flex-wrap justify-content-center">
            <span
              class="badge bg-white text-secondary border px-3 shadow-sm d-flex align-items-center justify-content-center gap-2"
              style="
                border-radius: 9px;
                font-size: 16px;
                font-weight: 500;
                min-width: 143px;
                min-height: 50px;
              "
            >
              <img
                :src="`../src/assets/${roomData.type}-blue.png`"
                style="width: 24px; height: 24px; object-fit: cover"
                alt="room type"
              />
              {{ roomData.type }}
            </span>
            <span
              class="badge bg-white text-secondary border px-3 shadow-sm d-flex align-items-center justify-content-center gap-2"
              style="
                border-radius: 9px;
                font-size: 16px;
                font-weight: 500;
                min-width: 143px;
                min-height: 50px;
              "
            >
              <img
                src="../assets/capacity-blue.png"
                style="width: 24px; height: 20px; object-fit: cover"
                alt="capacity"
              />
              {{ roomData.capacity }}
            </span>
            <span
              class="badge bg-white text-secondary border px-3 shadow-sm d-flex align-items-center justify-content-center gap-2"
              style="
                border-radius: 9px;
                font-size: 16px;
                font-weight: 500;
                min-width: 143px;
                min-height: 50px;
              "
            >
              <img
                src="../assets/floor-blue.png"
                style="width: 24px; height: 24px; object-fit: cover"
                alt="floor"
              />
              {{ getFloor(room_name) }}
            </span>
          </div>
        </div>

        <div
          class="description-card shadow-sm"
          style="height: 280px; max-width: 100%"
        >
          <div class="scroll-content">
            <p>{{ roomData.description || "No Details Provided" }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="row gx-5 mb-5 px-20 justify-content-between">
      <div class="col-lg-8">
        <div class="calendar-illustration-page">
          <div class="calendar-card">
            <div class="rings-container">
              <div class="ring-item" v-for="n in 6" :key="n">
                <div class="metal-ring"></div>
                <div class="paper-hole"></div>
              </div>
            </div>
            <div class="card-header-red">
              <h1 class="calendar-title">{{ room_name }} CALENDAR</h1>
            </div>
            <div class="card-body-white">
              <div class="iframe-container">
                <iframe
                  v-if="googleCalendarUrl"
                  :src="googleCalendarUrl"
                  frameborder="0"
                  scrolling="no"
                >
                </iframe>
              </div>
              <div class="page-fold"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-4 pt-4">
        <div
          class="reservation-card shadow-sm p-4 rounded-4 bg-white position-relative"
        >
          <div
            v-if="!isVerified"
            class="position-absolute w-100 h-100"
            style="
              top: 0;
              left: 0;
              z-index: 10;
              cursor: pointer;
              background-color: rgba(255, 255, 255, 0.4);
              border-radius: inherit;
            "
            @click.stop="showVerifyModal = true"
          ></div>

          <h4 class="fw-bold mb-3" style="color: #4c67eb">
            Room {{ room_name }} Reservation
          </h4>

          <div class="mb-2">
            <label class="form-label fw-semibold"
              >Title
              <span v-if="errors.title" class="text-danger small">{{
                errors.title
              }}</span>
            </label>
            <input
              v-model="form.title"
              type="text"
              maxlength="25"
              :class="[
                'form-control bg-light py-2',
                errors.title ? 'border border-danger' : 'border-0',
              ]"
              placeholder="e.g. Lecture for class 204212"
              @input="errors.title = ''"
            />
            <!-- <div class="text-end text-muted small mt-1" style="font-size: 12px;">{{ form.title.length }}/25</div> -->
          </div>

          <div class="mb-2">
            <label class="form-label fw-semibold"
              >Purpose of the reservation
              <span v-if="errors.purpose" class="text-danger small">{{
                errors.purpose
              }}</span>
            </label>
            <textarea
              v-model="form.purpose"
              :class="[
                'form-control bg-light custom-scroll',
                form.user_role === 'user'
                  ? isWeekly
                    ? 'purpose-sm'
                    : 'purpose-md'
                  : isWeekly
                    ? 'purpose-md'
                    : 'purpose-lg',
                errors.purpose ? 'border border-danger' : 'border-0',
              ]"
              placeholder="e.g. Lectures for course 204212 every Tuesday and Friday for 20 weeks."
              @input="errors.purpose = ''"
              maxlength="150"
            >
            </textarea>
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
                  <div class="d-flex align-items-center gap-2">
                    <span>{{ form.frequency }}</span>
                  </div>
                  <i
                    class="fas fa-chevron-down small ms-2"
                    style="cursor: pointer; font-size: 11px"
                  ></i>
                </button>
                <div
                  v-if="activePopup === 'frequency'"
                  @click.stop
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden"
                  style="width: 100%"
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
                  class="form-control bg-transparent border-0 shadow-none p-1"
                  style="width: 100%"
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
              }}</span>
            </label>
            <div
              :class="[
                'd-flex justify-content-between gap-1',
                errors.days_of_the_weeks
                  ? 'border border-danger rounded-2 p-1'
                  : '',
              ]"
            >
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
                style="font-size: 13px; padding: 8px 0"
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
                :popover="{
                  visibility: 'click',
                  class: 'custom-datepicker-popover',
                }"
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
                >
              </label>
              <button
                @click.stop="togglePopup('date')"
                :class="[
                  'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                  activePopup === 'date' ? 'input-active' : '',
                  errors.days_of_the_months ? 'border border-danger' : 'border',
                ]"
              >
                <span class="text-truncate">{{ monthText }}</span>
                <i
                  class="fas fa-chevron-down small ms-2"
                  style="cursor: pointer; font-size: 11px"
                ></i>
              </button>

              <div
                v-if="activePopup === 'date'"
                @click.stop
                class="custom-popup shadow rounded-3 p-3 bg-white"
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
                    class="btn btn-sm btn-light flex-fill text-mute fw-bold"
                  >
                    Clear
                  </button>
                  <button
                    @click="activePopup = null"
                    class="btn btn-sm btn-primary flex-fill fw-bold"
                  >
                    Done
                  </button>
                </div>
              </div>
              <!-- <div v-if="errors.days_of_the_months" class="text-danger small mt-1">{{ errors.days_of_the_months }}</div> -->
            </div>

            <div
              v-if="form.frequency === 'Yearly'"
              class="col-6 position-relative"
            >
              <label class="form-label fw-semibold"
                >Each Month
                <span v-if="errors.month" class="text-danger small">{{
                  errors.month
                }}</span>
              </label>
              <button
                @click.stop="togglePopup('month')"
                :class="[
                  'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                  activePopup === 'month' ? 'input-active' : '',
                  errors.month ? 'border border-danger' : 'border',
                ]"
              >
                <span class="text-truncate">
                  {{ yearText }}
                </span>
                <i
                  class="fas fa-chevron-down small ms-2"
                  style="cursor: pointer; font-size: 11px"
                ></i>
              </button>

              <div
                v-if="activePopup === 'month'"
                @click.stop
                class="custom-popup shadow rounded-3 p-3 bg-white"
                style="width: 280px; right: 0"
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
                    class="btn btn-sm btn-light flex-fill text-danger fw-bold"
                  >
                    Clear
                  </button>
                  <button
                    @click="activePopup = null"
                    class="btn btn-sm btn-light flex-fill text-primary fw-bold"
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
                  :class="[
                    'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                    activePopup === 'start_time' ? 'input-active' : '',
                    errors.time ? 'border border-danger' : 'border',
                  ]"
                >
                  <div class="d-flex align-items-center gap-2">
                    <i class="bi bi-clock" style="color: #4c67eb"></i>
                    <span>{{ form.start_time }}</span>
                  </div>
                  <i
                    class="fas fa-chevron-down small ms-2"
                    style="cursor: pointer; font-size: 11px"
                  ></i>
                </button>
                <div
                  v-if="activePopup === 'start_time'"
                  @click.stop
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden"
                  style="width: 100%"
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
                  :class="[
                    'form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
                    activePopup === 'end_time' ? 'input-active' : '',
                    errors.time ? 'border border-danger' : 'border',
                  ]"
                >
                  <div class="d-flex align-items-center gap-2">
                    <i class="bi bi-clock-history" style="color: #4c67eb"></i>
                    <span>{{ form.end_time }}</span>
                  </div>
                  <i
                    class="fas fa-chevron-down small ms-2"
                    style="cursor: pointer; font-size: 11px"
                  ></i>
                </button>
                <div
                  v-if="activePopup === 'end_time'"
                  @click.stop
                  class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden"
                  style="width: 100%"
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
              <span v-if="errors.to_professor" class="text-danger small mt-1">{{
                errors.to_professor
              }}</span>
            </label>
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
                  style="cursor: pointer; font-size: 11px"
                  @click.stop="togglePopup('professor')"
                ></i>
              </div>
              <div
                v-if="activePopup === 'professor'"
                @click.stop
                class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden"
                style="width: 100%"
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

          <div class="card-footer-action">
            <button
              @click="handleRequest"
              :disabled="isPreviewLoading"
              :class="[
                'btn w-100 py-2 fw-bold rounded-3 shadow-sm border-0',
                form.user_role === 'admin' ? 'btn-success' : 'btn-primary',
              ]"
            >
              <img
                v-if="form.user_role === 'admin'"
                src="../assets/correct.png"
                alt="Approve"
                class="fas me-2"
                style="width: 25px; height: 25px"
              />
              {{
                isPreviewLoading
                  ? form.user_role === "admin"
                    ? "Approving Reservation..."
                    : "Requesting Reservation..."
                  : form.user_role === "admin"
                    ? "Approve Reservation"
                    : "Request Reservation"
              }}
            </button>
          </div>
        </div>
      </div>
    </div>
    <transition name="modal-slide">
      <div v-if="showConfirmModal" class="modal-overlay">
        <div
          class="modal-content border-0 p-4"
          style="border-radius: 24px; width: 480px"
        >
          <h4 class="fw-bold text-center mb-1" style="color: #4c67eb">
            Confirm {{ room_name }} Reservation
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
              border-width: 10px;
              border-radius: 16px;
              background-color: #f9fafb;
              border-color: #ececec !important;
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
                    form.frequency === "Weekly"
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
          </div>

          <p class="text-center text-secondary mb-4" style="font-size: 16px">
            Would you like to proceed with this reservation request?
          </p>

          <div class="d-flex gap-3">
            <button
              @click="showConfirmModal = false"
              class="btn btn-light text-secondary w-100 h-12 py-3 fw-bold d-flex align-items-center justify-content-center"
              style="border-radius: 10px; font-size: 16px"
            >
              Cancel
            </button>
            <button
              @click="confirmRequest"
              class="btn btn-primary w-75 h-12 py-3 fw-bold d-flex align-items-center justify-content-center shadow-sm"
              style="border-radius: 10px; font-size: 16px"
            >
              Confirm
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>

  <PopUpAlert
    :visible="showErrorModal"
    title="UNAVAILABLE!"
    :message="errorMessage"
    icon="fas fa-xmark"
    iconWrapperClass="delete-bg"
    closeButtonClass="btn-delete"
    closeText="Close"
    @close="showErrorModal = false"
  >
    <div class="room-list-scroll custom-scroll mb-3">
      <div
        v-for="(err, index) in errorList"
        :key="index"
        :class="[
          'text-secondary fw-bold py-1',
          index !== errorList.length - 1 ? 'border-bottom' : '',
        ]"
      >
        {{ formatDate(err) }}
      </div>
    </div>
  </PopUpAlert>

  <PopUpAlert
    :visible="showVerifyModal"
    title="PLEASE VERIFY EMAIL"
    message="You need to verify your CMU account before making a reservation."
    icon="fas fa-envelope"
    iconWrapperClass="warning-bg"
    mode="confirm"
    confirmText="Go to Verify"
    cancelText="Cancel"
    confirmButtonClass="btn-warning-action"
    @confirm="goToVerify"
    @close="showVerifyModal = false"
  />

  <PopUpAlert
    :visible="showAdminOverwriteModal"
    title="OVERWRITE RESERVATION?"
    message="This room is already reserved during this time. Do you want to overwrite the existing reservation(s)?"
    icon="fas fa-exclamation-triangle"
    iconWrapperClass="warning-bg"
    mode="confirm"
    confirmText="Overwrite"
    cancelText="Cancel"
    confirmButtonClass="btn-warning-action"
    @confirm="confirmRequest"
    @close="showAdminOverwriteModal = false"
  >
    <div class="room-list-scroll custom-scroll mb-3 text-start px-1">
      <p class="text-danger small mb-3 fw-bold d-flex align-items-center">
        <i class="fas fa-info-circle me-2"></i> The following reservations will
        be canceled and replaced:
      </p>

      <div
        v-for="(item, index) in replacedList"
        :key="index"
        class="conflict-card p-3 mb-2 rounded-3 border"
      >
        <div class="d-flex justify-content-between align-items-start mb-2">
          <div
            class="fw-bold text-dark text-truncate pe-2"
            style="font-size: 15px"
          >
            {{ item.title }}
          </div>
          <div
            class="text-secondary small fw-medium text-truncate text-end"
            style="max-width: 45%"
          >
            <i class="fas fa-user-circle me-1 text-muted"></i> {{ item.owner }}
          </div>
        </div>

        <div class="mt-2 pt-2 border-top border-light">
          <div
            class="badge bg-danger bg-opacity-10 text-danger border border-danger border-opacity-25 px-2 py-2 w-100 text-start d-flex align-items-center"
            style="font-size: 13px"
          >
            <i class="fas fa-calendar-day me-2"></i>
            {{ formatDate(item.replaced_date) }}

            <span class="mx-2 text-danger opacity-50">|</span>

            <i class="far fa-clock me-1"></i>
            {{ item.time }}
          </div>
        </div>
      </div>
    </div>
  </PopUpAlert>

  <PopUpAlert
    :visible="showConflictModal"
    title="UPDATE CONFLICT"
    :message="conflictMessage"
    icon="fas fa-exclamation-triangle"
    iconWrapperClass="warning-bg"
    closeButtonClass="btn-warning-action"
    closeText="Refresh Page"
    @close="closeConflictModal"
  />
  <!-- </div> -->
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { useRouter, useRoute } from "vue-router";
import api from "@/services/api";
import Cookies from "js-cookie";
const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

import LoadingScreen from "@/components/Loading_screen.vue";
const isLoading = ref(true);
const isSendingData = ref(false);
const isPreviewLoading = ref(false);
import duckDot from "@/assets/duck-dot.png";
import duckSleep from "@/assets/duck-sleep.png";
import PopUpAlert from "@/components/pop_up_alert.vue";

const req_by = "";
const req_at = new Date();
const router = useRouter();
const route = useRoute();
const room_name = route.params.id || "";
const roomImages = ref([]);
//const user_role = localStorage.getItem("userRole");
const user_role = Cookies.get("userRole");

// --- Data ---
const frequencyOptions = ["Daily", "Weekly", "Monthly", "Yearly"];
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

// Generate Time Slots (07:00 - 21:00)
const timeSlots = [];
for (let i = 7; i <= 21; i++) {
  timeSlots.push(`${i.toString().padStart(2, "0")}:00`);
  if (i < 21) timeSlots.push(`${i.toString().padStart(2, "0")}:30`);
}

// Calculate min date (Today + 3 days)
const minDate = new Date();
minDate.setDate(minDate.getDate() + 3);

const form = ref({
  request_by: req_by,
  request_at: req_at,
  room_name: room_name,
  title: "",
  purpose: "",
  frequency: "Daily",
  every: 1,
  date: minDate,
  days_of_the_weeks: [-1, 0, 0, 0, 0, 0, 0, 0],
  days_of_the_months: [-1, ...Array(31).fill(0)],
  month: [-1, ...Array(12).fill(0)],
  start_time: "07:00",
  end_time: "21:00",
  user_role: user_role,
  to_professor: "",
});

const showErrorModal = ref(false);
const showConflictModal = ref(false);
const conflictMessage = ref("");
const showAdminOverwriteModal = ref(false);
const replacedList = ref([]);
const errorList = ref([]);
const errorMessage = ref("");
const errors = ref({});
const activePopup = ref(null); // 'date' or 'month' or null
const showConfirmModal = ref(false);
const professorSearch = ref(form.value.to_professor);
const justFocusedProfessor = ref(false);
const googleCalendarId = ref("");
const roomData = ref([]);

const activeProfessors = ref({});
const fetchActiveProfessors = async () => {
  try {
    const response = await api.get("/users/get_active_professor");
    activeProfessors.value = response.data;
  } catch (error) {
    console.error("Failed to load active professors:", error);
  }
};

const closeConflictModal = () => {
  showConflictModal.value = false;
  window.location.href = "/room_detail/" + room_name; // รีเฟรชหน้าเพื่ออัปเดตข้อมูล
};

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

const googleCalendarUrl = computed(() => {
  if (!googleCalendarId.value) return "";
  const encodedId = encodeURIComponent(googleCalendarId.value);
  const targetDate = new Date();
  targetDate.setDate(targetDate.getDate() + 3);
  const year = targetDate.getFullYear();
  const month = String(targetDate.getMonth() + 1).padStart(2, "0");
  const day = String(targetDate.getDate()).padStart(2, "0");
  const formattedDate = `${year}${month}${day}/${year}${month}${day}`;
  return `https://calendar.google.com/calendar/embed?src=${encodedId}&mode=WEEK&dates=${formattedDate}&ctz=Asia/Bangkok&showTitle=0&showNav=1&showDate=1&showPrint=0&showTabs=1&showCalendars=0&showTz=0&bgcolor=%23ffffff`;
});

const fetchRoomsData = async () => {
  try {
    const response = await api.get(`/room?room_name=${room_name}`);
    if (!response.data || response.data.length === 0) {
      router.replace("/404");
      return;
    }

    roomData.value = response.data[0];
    googleCalendarId.value = response.data[0].google_calendar_id;
  } catch (error) {
    console.error("Room Fetching Error:", error.response?.data);
    router.replace("/404");
  }
};

const fetchSyncCalendar = async () => {
  try {
    await api.post(`/room_calendar/sync_data/${room_name}`);
  } catch (error) {
    console.error("Calendar Syncing Error:", error.response?.data);
  }
};

const fetchRoomImage = async () => {
  try {
    const res = await api.get(`/room/get_all_images/${room_name}`);
    roomImages.value = res.data;
  } catch (error) {
    console.error("Failed to fetch room image ", error);
  }
};

const getFloor = (room_name) => {
  if (!room_name) return "-";

  const match = room_name.match(/\d/);
  if (match) {
    const floor_num = match[0];
    if (floor_num === "1") return "1st floor";
    if (floor_num === "2") return "2nd floor";
    if (floor_num === "3") return "3rd floor";
    return `${floor_num}th floor`;
  }
  return "-";
};

const isWeekly = computed(() => form.value.frequency === "Weekly");

const hasSecondColumn = computed(() => {
  return ["Monthly", "Yearly"].includes(form.value.frequency);
});

const unitLabel = computed(() => {
  const map = {
    Daily: "days",
    Weekly: "weeks",
    Monthly: "months",
    Yearly: "years",
  };
  const unit = map[form.value.frequency] || "units";
  return form.value.every > 1 ? unit : unit.slice(0, -1); // simple pluralization logic
});

const monthText = computed(() => {
  const dates = form.value.days_of_the_months
    .map((val, index) => (val === 1 ? index : null))
    .filter((val) => val !== null);
  return dates.length ? dates.join(", ") : "Select...";
});

const yearText = computed(() => {
  const count = form.value.month.filter((v) => v === 1).length;
  return count ? count + " Selected" : "Select...";
});

const selectedDaysText = computed(() => {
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
    if (form.value.days_of_the_weeks[i] === 1) {
      selected.push(fullDays[i - 1]);
    }
  }
  return selected.length ? selected.join(", ") : "None";
});

const selectedMonthsText = computed(() => {
  const selected = [];
  for (let i = 1; i <= 12; i++) {
    if (form.value.month[i] === 1) {
      selected.push(months[i - 1]);
    }
  }
  return selected.length ? selected.join(", ") : "None";
});

const formattedStartDate = computed(() => {
  if (!form.value.date) return "";
  return form.value.date.toLocaleDateString("en-GB", {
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

const end_timeSlots = computed(() => {
  const startIndex = timeSlots.indexOf(form.value.start_time);
  if (startIndex === -1) return timeSlots;
  return timeSlots.slice(startIndex + 1);
});

const currentIndex = ref(0);

const nextImage = () => {
  if (roomImages.value.length > 0) {
    currentIndex.value = (currentIndex.value + 1) % roomImages.value.length;
  }
};

const prevImage = () => {
  if (roomImages.value.length > 0) {
    currentIndex.value =
      (currentIndex.value - 1 + roomImages.value.length) %
      roomImages.value.length;
  }
};

const getImgAt = (offset) => {
  if (roomImages.value.length === 0) return "";
  const len = roomImages.value.length;
  const index = (((currentIndex.value + offset) % len) + len) % len;
  return roomImages.value[index];
};

const loadedImages = ref({});

const getImgIdAt = (offset) => {
  if (roomImages.value.length === 0) return null;
  const len = roomImages.value.length;
  const index = (((currentIndex.value + offset) % len) + len) % len;
  return roomImages.value[index];
};

const onImageLoad = (offset) => {
  const id = getImgIdAt(offset);
  if (id) loadedImages.value[id] = true;
};

const onImageError = (e, offset) => {
  const id = getImgIdAt(offset);
  if (id) loadedImages.value[id] = true;
  e.target.src = duckSleep;
};

// --- Methods ---
const togglePopup = (type) => {
  activePopup.value = activePopup.value === type ? null : type;
};

const closePopups = () => {
  activePopup.value = null;
  justFocusedProfessor.value = false;
};

onMounted(async () => {
  document.addEventListener("click", closePopups);
  await fetchActiveProfessors();
  await fetchRoomsData();
  await fetchSyncCalendar();
  await fetchRoomImage();
  isLoading.value = false;
});

onUnmounted(() => {
  document.removeEventListener("click", closePopups);
});

const toggleDay = (day) => {
  const index = days.indexOf(day) + 1;
  form.value.days_of_the_weeks[index] =
    form.value.days_of_the_weeks[index] === 1 ? 0 : 1;
  if (form.value.days_of_the_weeks.includes(1))
    errors.value.days_of_the_weeks = "";
};

const toggleDate = (date) => {
  // date is 1..31
  form.value.days_of_the_months[date] =
    form.value.days_of_the_months[date] === 1 ? 0 : 1;
  if (form.value.days_of_the_months.includes(1))
    errors.value.days_of_the_months = "";
};

const toggleMonth = (days_of_the_months) => {
  const index = months.indexOf(days_of_the_months) + 1;
  form.value.month[index] = form.value.month[index] === 1 ? 0 : 1;
  if (form.value.month.includes(1)) errors.value.month = "";
};

const selectFrequency = (freq) => {
  form.value.frequency = freq;
  activePopup.value = null;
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

const selectTime = (field, time) => {
  form.value[field] = time;
  activePopup.value = null;
  errors.value.time = "";

  if (field === "start_time") {
    const startIdx = timeSlots.indexOf(time);
    const endIdx = timeSlots.indexOf(form.value.end_time);

    // If new start time is >= current end time, push end time forward
    if (endIdx <= startIdx && startIdx + 1 < timeSlots.length) {
      form.value.end_time = timeSlots[startIdx + 1];
    }
  }
};

const handleProfessorFocus = () => {
  activePopup.value = "professor";
  justFocusedProfessor.value = true;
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
  if (freqMap[f.frequency] && !f[freqMap[f.frequency]].includes(1)) {
    errors.value[freqMap[f.frequency]] = "* Required";
  }

  if (f.start_time >= f.end_time)
    errors.value.time = "End time must be after start time";
  return !Object.keys(errors.value).length;
};

const previewData = ref(null);
const handleRequest = async () => {
  if (!validateForm()) return;

  isPreviewLoading.value = true;
  try {
    const payload = {
      title: form.value.title,
      propose: form.value.purpose,
      room_name: form.value.room_name,
      date: form.value.date.toISOString().split("T")[0],
      start_time: form.value.start_time,
      end_time: form.value.end_time,
      frequency: form.value.frequency.toLowerCase(),
      every: form.value.every,
      days_of_the_weeks: form.value.days_of_the_weeks,
      days_of_the_months: form.value.days_of_the_months,
      months: form.value.month,
      to_professor: form.value.to_professor,
    };

    const response = await api.post("/reservation/request_preview", payload, {
      headers: {
        Authorization: `Bearer ${Cookies.get("user_token")}`,
      },
    });

    if (response.data.is_valid) {
      previewData.value = response.data.succeeded_requests;

      // ถ้าระบบบอกว่า Valid (ผ่าน) แต่ดันมี replaced_requests ส่งมาด้วย
      // แปลว่าเป็น Admin ที่กำลังจองทับช่วงเวลาที่มีคนจองอยู่แล้ว
      if (
        response.data.replaced_requests &&
        response.data.replaced_requests.length > 0
      ) {
        replacedList.value = response.data.replaced_requests;
        showAdminOverwriteModal.value = true; // เปิด Popup เตือน Admin
      } else {
        // ถ้าเป็น Admin หรือ User ปกติที่จองเวลาว่างปกติ ให้แสดง Modal ยืนยันธรรมดา
        showConfirmModal.value = true;
      }
    } else {
      // กรณี User ปกติที่จองเวลาไม่ว่าง (is_valid = False)
      errorList.value = response.data.failed_requests;
      errorMessage.value = `The room is unavailable from ${form.value.start_time} - ${form.value.end_time}`;
      showErrorModal.value = true;
    }
  } catch (error) {
    console.error("Preview Error:", error);
    errors.value.general = error.response?.data?.detail || "Connection failed";
  } finally {
    isPreviewLoading.value = false;
  }
};

const confirmOverwriteRequest = async () => {
  isSendingData.value = true;
  showAdminOverwriteModal.value = false;

  try {
    const payload = {
      title: form.value.title,
      propose: form.value.purpose,
      room_name: form.value.room_name,
      date: form.value.date.toISOString().split("T")[0],
      start_time: form.value.start_time,
      end_time: form.value.end_time,
      frequency: form.value.frequency.toLowerCase(),
      every: form.value.every,
      days_of_the_weeks: form.value.days_of_the_weeks,
      days_of_the_months: form.value.days_of_the_months,
      months: form.value.month,
      to_professor: form.value.to_professor,
      force_overwrite: true,
    };

    const response = await api.post("/reservation/admin_overwrite", payload, {
      headers: { Authorization: `Bearer ${Cookies.get("user_token")}` },
    });

    if (response.data.status === "Success") {
      await router.push("/my_reservation");
      window.location.href = "/my_reservation";
    } else {
      conflictMessage.value = "Failed to overwrite. Please try again.";
      showConflictModal.value = true;
    }
  } catch (error) {
    conflictMessage.value =
      "Overwrite failed: " + (error.response?.data?.detail || error.message);
    showConflictModal.value = true;
  } finally {
    isSendingData.value = false;
  }
};

const confirmRequest = async () => {
  isSendingData.value = true;
  showConfirmModal.value = false;
  showAdminOverwriteModal.value = false;

  try {
    const response = await api.post(
      "/reservation/request_confirm",
      previewData.value,
    );

    if (response.data.status === "Success") {
      await router.push("/my_reservation");
      window.location.href = "/my_reservation";
    } else {
      // แทนที่ alert ด้วย popup
      conflictMessage.value =
        "This room was just reserved by another user. Please refresh this page to update.";
      showConflictModal.value = true;
    }
  } catch (error) {
    // ดักจับกรณี Backend โยน Error 409 Conflict กลับมา
    if (error.response && error.response.status === 409) {
      conflictMessage.value =
        error.response.data.detail ||
        "This room was just reserved by another user.";
      showConflictModal.value = true;
    } else {
      conflictMessage.value =
        "Confirmation failed: This room was just reserved by another user. Please refresh this page to update."; 
      showConflictModal.value = true;      
    }
  } finally {
    isSendingData.value = false;
  }
};

const isVerified = ref(Cookies.get("cmu_email") != "null");

// ตัวแปรควบคุมการแสดงผล Popup Verify
const showVerifyModal = ref(false);

// ฟังก์ชันสำหรับพาไปหน้า Verify.vue
const goToVerify = () => {
  showVerifyModal.value = false;
  router.push("/verify"); // เปลี่ยน Path ให้ตรงกับที่คุณตั้งไว้ใน Vue Router
};
</script>

<style scoped>
/* Card Structure */
.reservation-card {
  min-width: 370px;
  /* Fixed height ensures no jumping */
  /* min-height: 680px;  */
  height: 750px;
  min-height: 750px;
  height: auto;
  border: 1px solid #f0f0f0;
  display: flex;
  flex-direction: column;
  padding-bottom: 90px !important;
}
/* Dynamic Purpose Height */
.purpose-lg {
  height: 240px;
}
.purpose-sm {
  height: 120px;
}
.purpose-md {
  height: 160px;
}

/* Typography & Inputs */
.form-label {
  font-size: 13px;
  color: #626067;
  margin-bottom: 4px;
  font-size: 16px;
}

.form-control,
.form-select {
  font-size: 15px;
  border-radius: 8px;
  color: #626067;
}

.form-control:focus,
.form-select:focus,
.btn:focus,
.input-active {
  border-color: #4c67eb !important;
  box-shadow: 0 0 0 3px rgba(76, 103, 235, 0.1);
}

/* Change Placeholder Color */
::placeholder {
  color: #adb5bd; /* Replace with your desired color code */
  opacity: 1;
  font-size: 15px;
}

/* Custom Scrollbars for Textarea & Selects */
.custom-scroll {
  resize: none; /* Prevent manual resize */
}
.custom-scroll::-webkit-scrollbar {
  width: 6px;
}
.custom-scroll::-webkit-scrollbar-thumb {
  background-color: #ddd;
  border-radius: 10px;
}

/* Absolute Positioned Popups (Do not affect layout flow) */
.custom-popup {
  position: absolute;
  top: 105%; /* Just below input */
  left: 0;
  width: 240px;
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

/* Button Fixed at Bottom */
.card-footer-action {
  position: absolute;
  bottom: 24px;
  left: 24px;
  right: 24px;
}

.btn-primary {
  background-color: #4c67eb;
  border-color: #4c67eb;
}

.btn-primary:hover {
  background-color: #3b52c0 !important;
  border-color: #3b52c0 !important;
}

.btn-success {
  background-color: #55c02b;
  border-color: #55c02b;
  color: white;
}

.btn-success:hover {
  background-color: #46a322 !important;
  border-color: #46a322 !important;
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
  padding: 53px;
  border-radius: 16px;
  width: 450px;
  /* text-align: center; */
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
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
.object-fit-cover {
  object-fit: cover;
}

.fa-chevron-left:hover,
.fa-chevron-right:hover {
  opacity: 0.8 !important;
  transition: opacity 0.2s;
}

.nav-btn:active i {
  transform: scale(0.9);
  opacity: 0.5 !important;
}

.text-black-50:hover {
  color: #4c67eb !important;
  text-decoration: underline;
  transition: color 0.2s;
}

/* Calendar Styles */
.calendar-illustration-page {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
  padding-bottom: 20px;
}

.calendar-card {
  width: 100%;
  position: relative;
  box-shadow: 15px 15px 0px rgba(0, 0, 0, 0.1);
  border-radius: 24px;
  margin-top: 30px;
}

.rings-container {
  position: absolute;
  top: -35px;
  left: 0;
  width: 100%;
  display: flex;
  justify-content: space-evenly;
  padding: 0 40px;
  z-index: 10;
  pointer-events: none;
}

.ring-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.metal-ring {
  width: 14px;
  height: 55px;
  background: linear-gradient(90deg, #d4d4d4 100%);
  border-radius: 8px;
  box-shadow: 2px 2px 5px rgba(0, 0, 0, 0.3);
  z-index: 2;
}

.paper-hole {
  width: 22px;
  height: 22px;
  background-color: #2c2c2c;
  border-radius: 50%;
  position: absolute;
  top: 40px;
  box-shadow: inset 0 3px 6px rgba(0, 0, 0, 0.6);
  z-index: 1;
}

.card-header-red {
  background-color: #e14343;
  padding: 30px 20px 20px;
  border-radius: 24px 24px 0 0;
  text-align: center;
  position: relative;
  z-index: 5;
}

.calendar-title {
  color: white;
  margin: 0;
  font-size: 30px;
  font-weight: 800;
  letter-spacing: 1px;
  text-shadow: 2px 2px 0px rgba(0, 0, 0, 0.15);
}

.card-body-white {
  background-color: #ffffff;
  padding: 23px 40px;
  border-radius: 0 0 24px 24px;
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.iframe-container {
  border-radius: 12px;
  overflow: hidden;
  border: 2px solid #f0f0f0;
  background-color: #fafafa;
  position: relative;
  z-index: 2;
}

.iframe-container iframe {
  width: 100%;
  min-height: 750px;
  display: block;
}

.page-fold {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, transparent 50%, #e0e0e0 50%);
  border-bottom-right-radius: 24px;
  box-shadow: -4px -4px 10px rgba(0, 0, 0, 0.05);
  z-index: 3;
}
</style>

<style>
/* Global style for VCalendar popover to override colors */
.custom-datepicker-popover {
  --vc-blue-600: #4c67eb;
  --vc-blue-500: #4c67eb;
  --vc-blue-700: #3b52c0;
}

.room-list-scroll {
  max-height: 150px;
  overflow-y: auto;
  background: #f8f9fa;
  border-radius: 10px;
  padding: 10px;
  margin-bottom: 20px;
}

.info-badge {
  background: white;
  border: 1px solid #eee;
  padding: 12px 25px;
  border-radius: 12px;
  color: #888;
  font-weight: 500;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02);
}

/* Slider Layout */
.slider-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.main-img-container {
  width: 70%;
  height: 90%;
  z-index: 3;
  position: relative;
  border-radius: 20px;
  overflow: hidden;
  transition: all 0.5s ease;
}

.main-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.side-img {
  width: 50%;
  height: 70%;
  position: absolute;
  top: 15%;
  z-index: 1;
  opacity: 0.4;
  border-radius: 20px;
  overflow: hidden;
  filter: blur(2px);
  cursor: pointer;
  transition: all 0.5s ease;
}

.left-img {
  left: 0;
}
.right-img {
  right: 0;
}

.side-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Navigation */
.nav-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  background: transparent;
  border: none;
  color: white;
  font-size: 3.5rem;
  text-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
  transition: 0.3s;
}
.nav-arrow:hover {
  opacity: 0.7;
}
.left {
  left: 20px;
}
.right {
  right: 20px;
}

/* Fixed Description Box */
.description-card {
  background: white;
  border: 1px solid #efefef;
  border-radius: 20px;
  height: 350px; /* Fixed height */
  padding: 30px;
  display: flex;
  flex-direction: column;
}

.scroll-content {
  overflow-y: auto;
  height: 100%;
  padding-right: 10px;
}

/* Custom Scrollbar */
.scroll-content::-webkit-scrollbar {
  width: 6px;
}
.scroll-content::-webkit-scrollbar-thumb {
  background-color: #e0e0e0;
  border-radius: 10px;
}

.description-card p {
  font-size: 1.1rem;
  line-height: 1.8;
  color: #555;
  text-align: left;
}

.conflict-card {
  background-color: #fcfcfc;
  transition: all 0.2s ease;
  border-color: #e9ecef !important;
}

.conflict-card:hover {
  background-color: #fffafb;
  border-color: #ffcdd2 !important;
  box-shadow: 0 2px 8px rgba(220, 53, 69, 0.08);
}

/* ปรับให้ Scrollbar ดูลื่นไหลขึ้นถ้ามีรายการทับกันหลายอัน */
.room-list-scroll {
  max-height: 220px;
  overflow-y: auto;
  overflow-x: hidden;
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
</style>
