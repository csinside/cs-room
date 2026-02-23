<template>
  <div class="d-flex justify-content-center p-4 bg-light min-vh-100">
    <div class="reservation-card shadow-sm p-4 rounded-4 bg-white position-relative">
      
      <h4 class="fw-bold mb-3" style="color: #4C67EB">Room {{ room }} Reservation</h4>

      <div class="mb-2">
        <label class="form-label fw-semibold">Title 
          <span v-if="errors.title" class="text-danger small">{{ errors.title }}</span>
        </label>
        <input 
          v-model="form.title" type="text" 
          :class="['form-control bg-light py-2', errors.title ? 'border border-danger' : 'border-0']" placeholder="e.g. lecture for 204212" 
          @input="errors.title = ''">
      </div>

      <div class="mb-2">
        <label class="form-label fw-semibold">Purpose of the reservation 
          <span v-if="errors.purpose" class="text-danger small">{{ errors.purpose }}</span>
        </label>
        <textarea 
          v-model="form.purpose" 
          :class="['form-control bg-light custom-scroll', form.user_role === 'user' ? (isWeekly ? 'purpose-sm' : 'purpose-md') : (isWeekly ? 'purpose-md' : 'purpose-lg'), errors.purpose ? 'border border-danger' : 'border-0']" 
          placeholder="e.g. lectures for course 204212 every Tuesday and Friday for 20 weeks."
          @input="errors.purpose = ''">
        </textarea>
      </div>

      <div class="row g-2 mb-3">
        <div class="col-6">
          <label class="form-label fw-semibold">Frequency</label>
          <div class="position-relative">
            <button @click.stop="togglePopup('frequency')" 
            :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center border', 
            activePopup === 'frequency' ? 'input-active' : '']">
              <div class="d-flex align-items-center gap-2">
                <i class="bi bi-arrow-repeat" style="color: #4C67EB"></i>
                <span>{{ form.frequency }}</span>
              </div>
              <i class="bi bi-chevron-down small"></i>
            </button>
            <div v-if="activePopup === 'frequency'" @click.stop class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden" style="width: 100%;">
              <div class="list-scroll custom-scroll">
                <div v-for="freq in frequencyOptions" :key="freq" @click.stop="selectFrequency(freq)" :class="['popup-item list-item', form.frequency === freq ? 'active' : '']">{{ freq }}</div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-6">
          <label class="form-label fw-semibold">For</label>
          <div class="d-flex align-items-center bg-light rounded-3 px-2 py-1">
            <input v-model="form.every" type="number" min="1" class="form-control bg-transparent border-0 shadow-none p-1" style="width: 100%;">
            <span class="text-muted small text-nowrap ms-2">{{ unitLabel }}</span>
          </div>
        </div>
      </div>

      <div v-if="isWeekly" class="mb-3">
        <label class="form-label fw-semibold">Each Day 
          <span v-if="errors.days_of_the_weeks" class="text-danger small">{{ errors.days_of_the_weeks }}</span>
        </label>
        <div :class="['d-flex justify-content-between gap-1', errors.days_of_the_weeks ? 'border border-danger rounded-2 p-1' : '']">
          <button 
            v-for="(day, index) in days" :key="day"
            @click="toggleDay(day)"
            type="button"
            :class="['btn btn-sm flex-fill rounded-2 border-0', form.days_of_the_weeks[index + 1] === 1 ? 'btn-primary' : 'bg-light text-muted']"
            style="font-size: 13px; padding: 8px 0;"
          >
            {{ day }}
          </button>
        </div>
      </div>

      <div class="row g-2 mb-3">
        <div :class="[hasSecondColumn ? 'col-6' : 'col-12']">
          <label class="form-label fw-semibold">Start Date</label>
          <VDatePicker v-model="form.date" :min-date="minDate" :masks="{ input: 'DD MMM YYYY' }" color="blue" :popover="{ class: 'custom-datepicker-popover' }">
            <template #default="{ inputValue, inputEvents }">
              <button class="form-control bg-white border shadow-sm py-2 d-flex align-items-center gap-2 text-start" v-on="inputEvents">
                 <i class="fas fa-calendar-alt me-2" style="color: #626067;"></i>
                <span style="color: #626067">{{ inputValue || 'Select Date' }}</span>
              </button>
            </template>
          </VDatePicker>
        </div>

        <div v-if="form.frequency === 'Monthly'" class="col-6 position-relative">
          <label class="form-label fw-semibold">Each Date 
            <span v-if="errors.days_of_the_months" class="text-danger small">{{ errors.days_of_the_months }}</span>
          </label>
          <button 
            @click.stop="togglePopup('date')"
            :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center', activePopup === 'date' ? 'input-active' : '',
            errors.days_of_the_months ? 'border border-danger' : 'border']"
          >
            <span class="text-truncate">{{ monthText }}</span>
            <i class="bi bi-chevron-down small"></i>
          </button>

          <div v-if="activePopup === 'date'" @click.stop class="custom-popup shadow rounded-3 p-3 bg-white">
            <div class="d-flex flex-wrap gap-1 justify-content-center">
              <div v-for="n in 31" :key="n" 
                   @click.stop="toggleDate(n)"
                   :class="['popup-item day', form.days_of_the_months[n] === 1 ? 'active' : '']">
                {{ n }}
              </div>
            </div>
            <div class="d-flex gap-2 mt-2">
              <button @click="clearSelection('date')" class="btn btn-sm btn-light flex-fill text-mute fw-bold">Clear</button>
              <button @click="activePopup = null" class="btn btn-sm btn-primary flex-fill fw-bold">Done</button>
            </div>
          </div>
          <!-- <div v-if="errors.days_of_the_months" class="text-danger small mt-1">{{ errors.days_of_the_months }}</div> -->
        </div>

        <div v-if="form.frequency === 'Yearly'" class="col-6 position-relative">
          <label class="form-label fw-semibold">Each Month 
            <span v-if="errors.month" class="text-danger small">{{ errors.month }}</span>
          </label>
          <button 
             @click.stop="togglePopup('month')"
             :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center', activePopup === 'month' ? 'input-active' : '', errors.month ? 'border border-danger' : 'border']"
          >
            <span class="text-truncate">
              {{ yearText }}
            </span>
            <i class="bi bi-chevron-down small"></i>
          </button>

           <div v-if="activePopup === 'month'" @click.stop class="custom-popup shadow rounded-3 p-3 bg-white" style="width: 280px; right: 0;">
            <div class="d-flex flex-wrap gap-2 justify-content-center">
              <div v-for="(m, index) in months" :key="m" 
                   @click.stop="toggleMonth(m)"
                   :class="['popup-item month', form.month[index + 1] === 1 ? 'active' : '']">
                {{ m.substring(0, 3) }}
              </div>
            </div>
            <div class="d-flex gap-2 mt-2">
              <button @click="clearSelection('month')" class="btn btn-sm btn-light flex-fill text-danger fw-bold">Clear</button>
              <button @click="activePopup = null" class="btn btn-sm btn-light flex-fill text-primary fw-bold">Done</button>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-2 mb-3">
        <div class="col-6">
          <label class="form-label fw-semibold">Start Time</label>
          <div class="position-relative">
            <button @click.stop="togglePopup('start_time')" :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center', activePopup === 'start_time' ? 'input-active' : '', errors.time ? 'border border-danger' : 'border']">
              <div class="d-flex align-items-center gap-2">
                <i class="bi bi-clock" style="color: #4C67EB"></i>
                <span>{{ form.start_time }}</span>
              </div>
              <i class="bi bi-chevron-down small"></i>
            </button>
            <div v-if="activePopup === 'start_time'" @click.stop class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden" style="width: 100%;">
              <div class="list-scroll custom-scroll">
                <div v-for="time in timeSlots" :key="time" @click.stop="selectTime('start_time', time)" :class="['popup-item list-item', form.start_time === time ? 'active' : '']">{{ time }}</div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-6">
          <label class="form-label fw-semibold">End Time</label>
          <div class="position-relative">
            <button @click.stop="togglePopup('end_time')" :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center', activePopup === 'end_time' ? 'input-active' : '', errors.time ? 'border border-danger' : 'border']">
              <div class="d-flex align-items-center gap-2">
                <i class="bi bi-clock-history" style="color: #4C67EB"></i>
                <span>{{ form.end_time }}</span>
              </div>
              <i class="bi bi-chevron-down small"></i>
            </button>
            <div v-if="activePopup === 'end_time'" @click.stop class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden" style="width: 100%;">
              <div class="list-scroll custom-scroll">
                <div v-for="time in end_timeSlots" 
                  :key="time" @click.stop="selectTime('end_time', time)" 
                  :class="['popup-item list-item', form.end_time === time ? 'active' : '']">{{ time }}</div>
              </div>
            </div>
          </div>
        </div>
        <div v-if="errors.time" class="col-12 text-danger small mt-1">{{ errors.time }}</div>
      </div>
      
      <div v-if="form.user_role === 'user'" class="mb-3">
        <label class="form-label fw-semibold">Professor
          <span v-if="errors.to_professor" class="text-danger small mt-1">{{ errors.to_professor }}</span>
        </label>
        <div class="position-relative">
          <button @click.stop="togglePopup('professor')" 
           :class="['form-control bg-white shadow-sm py-2 text-start d-flex justify-content-between align-items-center',
           activePopup === 'professor' ? 'input-active' 
           : '', errors.to_professor ? 'border border-danger' 
           : 'border']">
            <div class="d-flex align-items-center gap-2">
              <i class="fas fa-user-tie" style="color: #626067"></i>
              <span>{{ form.to_professor || 'Select Professor' }}</span>
            </div>
            <i class="bi bi-chevron-down small"></i>
          </button>
          <div v-if="activePopup === 'professor'" @click.stop class="custom-popup shadow rounded-3 p-0 bg-white overflow-hidden" style="width: 100%;">
            <div class="list-scroll custom-scroll">
              <div v-for="prof in professor" :key="prof" @click.stop="selectProfessor(prof)" :class="['popup-item list-item', form.to_professor === prof ? 'active' : '']">{{ prof }}</div>
            </div>
          </div>
        </div>
      </div>
      

      <div class="card-footer-action">
        <button @click="handleRequest" class="btn btn-primary w-100 py-2 fw-bold rounded-3 shadow-sm border-0">
          Request Reservation
        </button>
      </div>

      <!-- <div v-if="showConfirmModal" class="modal-overlay">
        <div class="modal-content">
          <h4 class="fw-bold mb-3 text-center" style="color: #4C67EB">Confirm {{ room }} Reservation</h4>
          <div class="text-muted mb-4 text-start">
            <div class="d-flex align-items-start mb-2">
              <span class="fw-bold text-black me-2 flex-shrink-0" style="min-width: 80px;">Title:</span>
              <span class="text-break">{{ form.title }}</span>
            </div>
            <div class="d-flex align-items-start mb-2">
              <span class="fw-bold text-black me-2 flex-shrink-0" style="min-width: 80px;">Purpose:</span>
              <span class="text-break">{{ form.purpose }}</span>
            </div>
            <div class="d-flex align-items-start mb-2">
              <span class="fw-bold text-black me-2 flex-shrink-0" style="min-width: 80px;">Frequency:</span>
              <span>{{ form.frequency }} for {{ form.every }} {{ unitLabel }}</span>
            </div>
            <div v-if="form.frequency !== 'Daily'" class="d-flex align-items-start mb-2">
              <span class="fw-bold text-black text-nowrap me-2 flex-shrink-0" style="min-width: 80px;">
                {{ form.frequency === 'Weekly' ? 'Each Day' : (form.frequency === 'Monthly' ? 'Each Date' : 'Each Month') }}:
              </span>
              <span class="text-break" style="line-height: 1.6;">
                {{ form.frequency === 'Weekly' ? selectedDaysText : (form.frequency === 'Monthly' ? monthText : selectedMonthsText) }}
              </span>
            </div>
            <div class="d-flex align-items-start mb-2">
              <span class="fw-bold text-black me-2 flex-shrink-0" style="min-width: 80px;">Start Date:</span>
              <span>{{ formattedStartDate }}</span>
            </div>
            <div class="d-flex align-items-start">
              <span class="fw-bold text-black me-2 flex-shrink-0" style="min-width: 80px;">Time:</span>
              <span>{{ form.start_time }} - {{ form.end_time }}</span>
            </div>
          </div>
          
          <p class="text-center text-dark">Would you like to proceed with this reservation?</p>
          <div class="d-flex justify-content-center gap-2">
            <button @click="showConfirmModal = false" class="fw-bold btn btn-light px-5">Cancel</button>
            <button @click="confirmRequest" class="fw-bold  btn btn-primary px-5">Confirm</button>
          </div>
        </div>
      </div> -->

      <div v-if="showConfirmModal" class="modal-overlay">
        <div class="modal-content border-0 p-4" style="border-radius: 24px; width: 500px;">
          
          <h3 class="fw-bold text-center mb-1" style="color: #4C67EB">Confirm {{ room }} Reservation</h3>
          <p class="text-center text-secondary small mb-4 pb-1" style="font-size: 16px;">Please review your booking details</p>

          <div class="border p-4 mb-4" style="border-radius: 16px; background-color: #fcfcfc; border-color: #f0f0f0 !important;">
            
            <div class="mb-3">
              <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 13px; letter-spacing: 0.5px;">Title</label>
              <div class="fw-bold text-dark" style="font-size: 15px;">{{ form.title }}</div>
            </div>

            <div class="mb-3">
              <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 13px; letter-spacing: 0.5px;">Purpose</label>
              <div class="text-secondary" style="font-size: 15px; line-height: 1.5;">{{ form.purpose }}</div>
            </div>

            <div v-if="form.user_role === 'user'" class="mb-3">
              <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 13px; letter-spacing: 0.5px;">Professor</label>
              <div class="text-secondary" style="font-size: 15px;">{{ form.to_professor }}</div>
            </div>

            <hr class="text-black-50 opacity-10 my-4">

            <div class="row g-3">
              
              <div class="col-6 d-flex align-items-start gap-2">
                <i class="bi bi-calendar mt-1" style="font-size: 18px; color: #4C67EB;"></i>
                <div>
                  <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 10px; letter-spacing: 0.5px;">Start Date</label>
                  <div class="text-dark fw-medium" style="font-size: 14px;">{{ formattedStartDate }}</div>
                </div>
              </div>
              
              <div class="col-6 d-flex align-items-start gap-2">
                <i class="bi bi-arrow-repeat mt-1" style="font-size: 18px; color: #4C67EB;"></i>
                <div>
                  <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 10px; letter-spacing: 0.5px;">Frequency</label>
                  <div class="text-dark fw-medium" style="font-size: 14px;">{{ form.frequency }} ({{ form.every }} {{ unitLabel }})</div>
                </div>
              </div>

              <div class="col-12 d-flex align-items-start gap-2 mt-4">
                <i class="bi bi-clock mt-1" style="font-size: 18px; color: #4C67EB;"></i>
                <div>
                  <label class="text-muted fw-bold text-uppercase d-block mb-1" style="font-size: 10px; letter-spacing: 0.5px;">Time Window</label>
                  <div class="text-dark fw-medium" style="font-size: 14px;">{{ form.start_time }} — {{ form.end_time }}</div>
                </div>
              </div>

            </div>
          </div>

          <p class="text-center text-secondary mb-4" style="font-size: 16px;">Would you like to proceed with this reservation request?</p>
          
          <div class="d-flex flex-column gap-2">
            <button @click="confirmRequest" class="btn btn-primary w-100 py-3 fw-bold shadow-sm" style="border-radius: 12px; background-color: #4C67EB; border-color: #4C67EB; font-size: 16px;">
              Confirm Reservation
            </button>
            <button @click="showConfirmModal = false" class="btn text-secondary w-100 py-2 fw-medium border-0 bg-transparent" style="font-size: 15px;">
              Cancel
            </button>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter, useRoute } from "vue-router";
import api from "@/services/api";
import allRoom from '@/moc-data/all_room.json';
import professors from '@/moc-data/professor_list.json';


const req_by = '';
const req_at = new Date();
const room = allRoom[0]["room_name"];
const router = useRouter();
const route = useRoute();
const user_role = localStorage.getItem("userRole");
// console.log(user_role)
const professor = professors

// --- Data ---
const frequencyOptions = ['Daily', 'Weekly', 'Monthly', 'Yearly'];
const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

// Generate Time Slots (07:00 - 21:00)
const timeSlots = [];
for (let i = 7; i <= 21; i++) {
  timeSlots.push(`${i.toString().padStart(2, '0')}:00`);
  if (i < 21) timeSlots.push(`${i.toString().padStart(2, '0')}:30`);
}

// Calculate min date (Today + 3 days)
const minDate = new Date();
minDate.setDate(minDate.getDate() + 3);

const form = ref({
  "request_by": req_by,
  "request_at": req_at,
  "room_name": room,
  "title": '',
  "purpose": '',
  "frequency": 'Daily',
  "every": 1,
  "date": minDate, 
  "days_of_the_weeks": [-1, 0, 0, 0, 0, 0, 0, 0],
  "days_of_the_months": [-1, ...Array(31).fill(0)],
  "month": [-1, ...Array(12).fill(0)],
  "start_time": '07:00',
  "end_time": '21:00',
  "user_role": user_role,
  "to_professor": ''
});

const errors = ref({});
const activePopup = ref(null); // 'date' or 'month' or null
const showConfirmModal = ref(false);

// --- Computed ---
const isWeekly = computed(() => form.value.frequency === 'Weekly');

const hasSecondColumn = computed(() => {
  return ['Monthly', 'Yearly'].includes(form.value.frequency);
});

const unitLabel = computed(() => {
  const map = {
    Daily: 'days',
    Weekly: 'weeks',
    Monthly: 'months',
    Yearly: 'years'
  };
  const unit = map[form.value.frequency] || 'units';
  return form.value.every > 1 ? unit : unit.slice(0, -1); // simple pluralization logic
});

const monthText = computed(() => {
  const dates = form.value.days_of_the_months
    .map((val, index) => val === 1 ? index : null)
    .filter(val => val !== null);
  return dates.length ? dates.join(', ') : 'Select...';
});

const yearText = computed(() => {
  const count = form.value.month.filter(v => v === 1).length;
  return count ? count + ' Selected' : 'Select...';
});

const selectedDaysText = computed(() => {
  const fullDays = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const selected = [];
  for (let i = 1; i <= 7; i++) {
    if (form.value.days_of_the_weeks[i] === 1) {
      selected.push(fullDays[i - 1]);
    }
  }
  return selected.length ? selected.join(', ') : 'None';
});

const selectedMonthsText = computed(() => {
  const selected = [];
  for (let i = 1; i <= 12; i++) {
    if (form.value.month[i] === 1) {
      selected.push(months[i - 1]);
    }
  }
  return selected.length ? selected.join(', ') : 'None';
});

const formattedStartDate = computed(() => {
  if (!form.value.date) return '';
  return form.value.date.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  });
});

const end_timeSlots = computed(() => {
  const startIndex = timeSlots.indexOf(form.value.start_time);
  if (startIndex === -1) return timeSlots;
  return timeSlots.slice(startIndex + 1);
});

// --- Methods ---
const togglePopup = (type) => {
  activePopup.value = activePopup.value === type ? null : type;
};

const closePopups = () => {
  activePopup.value = null;
};

onMounted(() => {
  document.addEventListener('click', closePopups);
});

onUnmounted(() => {
  document.removeEventListener('click', closePopups);
});

const toggleDay = (day) => {
  const index = days.indexOf(day) + 1;
  form.value.days_of_the_weeks[index] = form.value.days_of_the_weeks[index] === 1 ? 0 : 1;
  if (form.value.days_of_the_weeks.includes(1)) errors.value.days_of_the_weeks = '';
};

const toggleDate = (date) => {
  // date is 1..31
  form.value.days_of_the_months[date] = form.value.days_of_the_months[date] === 1 ? 0 : 1;
  if (form.value.days_of_the_months.includes(1)) errors.value.days_of_the_months = '';
};

const toggleMonth = (days_of_the_months) => {
  const index = months.indexOf(days_of_the_months) + 1;
  form.value.month[index] = form.value.month[index] === 1 ? 0 : 1;
  if (form.value.month.includes(1)) errors.value.month = '';
};

const selectFrequency = (freq) => {
  form.value.frequency = freq;
  activePopup.value = null;
};

const selectProfessor = (prof) => {
  form.value.to_professor = prof;
  activePopup.value = null;
  errors.value.to_professor = '';
};

const selectTime = (field, time) => {
  form.value[field] = time;
  activePopup.value = null;
  errors.value.time = '';

  if (field === 'start_time') {
    const startIdx = timeSlots.indexOf(time);
    const endIdx = timeSlots.indexOf(form.value.end_time);
    
    // If new start time is >= current end time, push end time forward
    if (endIdx <= startIdx && startIdx + 1 < timeSlots.length) {
      form.value.end_time = timeSlots[startIdx + 1];
    }
  }
};

const clearSelection = (type) => {
  if (type === 'date') form.value.days_of_the_months = [-1, ...Array(31).fill(0)];
  if (type === 'month') form.value.month = [-1, ...Array(12).fill(0)];
};

const validateForm = () => {
  errors.value = {};
  const f = form.value;
  if (!f.title.trim()) errors.value.title = '* Required';
  if (!f.purpose.trim()) errors.value.purpose = '* Required';
  if (f.user_role === 'user' && !f.to_professor) errors.value.to_professor = '* Required';

  const freqMap = { Weekly: 'days_of_the_weeks', Monthly: 'days_of_the_months', Yearly: 'month' };
  if (freqMap[f.frequency] && !f[freqMap[f.frequency]].includes(1)) {
    errors.value[freqMap[f.frequency]] = '* Required';
  }

  if (f.start_time >= f.end_time) errors.value.time = 'End time must be after start time';
  return !Object.keys(errors.value).length;
};

const previewData = ref(null);
const handleRequest = async () => {
  if (!validateForm()) return;

  try {
    // Prepare the data to match your FastAPI "ReservationForm" Pydantic model
    const payload = {
      title: form.value.title,
      propose: form.value.purpose,
      room_name: form.value.room_name,
      date: form.value.date.toISOString().split('T')[0], // Format to YYYY-MM-DD
      start_time: form.value.start_time,
      end_time: form.value.end_time,
      frequency: form.value.frequency.toLowerCase(),
      every: form.value.every,
      days_of_the_weeks: form.value.days_of_the_weeks,
      days_of_the_months: form.value.days_of_the_months,
      months: form.value.month,
      to_professor: form.value.to_professor
    };

    const response = await api.post("/reservation/request_preview", payload, {
      headers : { Authorization: `Bearer ${localStorage.getItem('user_token')}`}
    });
    if (response.data.is_valid) {
      // Store the preview data so confirmRequest can use it
      previewData.value = response.data.succeeded_requests;
      showConfirmModal.value = true;
    } else {
      const failedDates = response.data.failed_requests.join(', ');
      errors.value.general = `Room unavailable on: ${failedDates}`;
      alert(errors.value.general);
    }
  } catch (error) {
    console.error("Preview Error:", error);
    errors.value.general = error.response?.data?.detail || "Connection failed";
  }
};

const confirmRequest = async () => {
  try {
    // Send the previewData (ReservationConfirm model) back to the server
    const response = await api.post("/reservation/request_confirm", previewData.value);
    
    if (response.data.status === "Success") {
      await alert(response.data.message);
      showConfirmModal.value = false;
      await router.push("/my_reservation");
      window.location.href = "/my_reservation";
      // Optional: Reset form or redirect
    }
  } catch (error) {
    alert("Confirmation failed: " + error.response.message);
  }

  //console.log("Sending data to moc-data/from_test.json");
  //console.log(JSON.stringify(form.value, null, 2));
  //showConfirmModal.value = false;
};
</script>

<style scoped>
/* Card Structure */
.reservation-card {
  width: 420px;
  /* Fixed height ensures no jumping */
  /* min-height: 680px;  */
  height: 750px;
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
  height: 80px; 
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

.form-control, .form-select {
  font-size: 15px;
  border-radius: 8px;
  color: #626067;

}

.form-control:focus, .form-select:focus, .btn:focus, .input-active {
  border-color: #4C67EB !important;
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
  background-color: #4C67EB;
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
  background-color: #4C67EB;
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
  box-shadow: 0 10px 25px rgba(0,0,0,0.2);
}

</style>

<style>
/* Global style for VCalendar popover to override colors */
.custom-datepicker-popover {
  --vc-blue-600: #4C67EB;
  --vc-blue-500: #4C67EB;
  --vc-blue-700: #3b52c0;
}
</style>
