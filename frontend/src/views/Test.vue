<template>

  <div class="calendar-app">
    <div class="settings">
      <h3>Schedule Settings</h3>
      <div class="row">
        <label>Repeat:</label>
        <select v-model="state.mode">
          <option value="daily">Daily</option>
          <option value="weekly">Weekly</option>
        </select>
      </div>

      <div v-if="state.mode === 'weekly'" class="weekday-picker">
        <label>Repeat on:</label>
        <div class="button-group">
          <button
            v-for="(day, index) in dayNames"
            :key="day"
            :class="{ active: state.selectedDayBinary[index] === 1 }"
            @click="toggleDay(index)"
          >
            {{ day }}
          </button>
        </div>
      </div>

      <div class="row">
        <label>End after ({{ state.mode }}s):</label>
        <input type="number" v-model.number="state.amount" min="1" />
      </div>
      <div class="row">
        <label> Separated </label>
        <input type="number" v-model.number="state.sep" value="0" min="0" />
      </div>
    </div>
  </div>
  <VCalendar :attributes="dynamicAttributes" :columns="3" expanded borderless />
  <VCalendar
    :initial-page="{ month: 4, year: 2019 }"
    :color="selectedColor"
    :attributes="attrs"
  />
</template>

<script setup>
import { ref, computed } from "vue";

const selectedColor = ref('blue');
const attrs = ref([
  {
    key: 'test',
    highlight: true,
    dates: { start: new Date(2019, 3, 15), end: new Date(2019, 3, 19) },
  }
]);

const today = new Date();
const dayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

const state = ref({
  mode: "daily",
  amount: 4,
  sep: 0,
  selectedDayBinary: [0, 1, 0, 1, 0, 0, 0], // sun -> sat
  monthlyDays: [1, 15],
});

const toggleDay = (index) => {
  state.value.selectedDayBinary[index] ^= 1;
};

const calculateUntil = (mode, amount) => {
  const d = new Date(today);
  if (mode === "daily") d.setDate(d.getDate() + amount + 1);
  if (mode === "weekly") d.setDate(d.getDate() + amount * 7);
  return d;
};

const dynamicAttributes = computed(() => {
  const { mode, amount, sep, selectedDayBinary, monthlyDays } = state.value;

  const attr = {
    highlight: "blue",
    dates: {
      start: new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1),
      repeat: {
        until: calculateUntil(mode, amount),
      },
    },
  };

  //Daily
  if (mode === "daily") {
    attr.dates.repeat.every = [sep + 1, "days"];
  }
  // Weekly
  else if (mode === "weekly") {
    attr.dates.repeat.every = [sep + 1, "weeks"];
    attr.dates.repeat.weekdays = selectedDayBinary
      .map((val, i) => (val === 1 ? i + 1 : null))
      .filter((v) => v !== null);
  }

  return [attr];
});
</script>

<style scoped>
.calendar-app {
  max-width: 450px;
  margin: auto;
  padding: 20px;
}
.settings {
  background: #f9f9f9;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
}
.row {
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.button-group {
  display: flex;
  gap: 5px;
  margin-top: 5px;
}
button {
  padding: 10px;
  cursor: pointer;
  border: 1px solid #ccc;
  background: white;
  border-radius: 4px;
  flex: 1;
}
button.active {
  background: #3182ce;
  color: white;
  border-color: #3182ce;
}
input,
select {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}
h3 {
  margin-top: 0;
  color: #333;
}

.calendar-wrapper {
  display: flex;
  justify-content: center; /* Centers horizontally */
  align-items: center; /* Centers vertically if parent has height */
  width: 100%;
  padding: 20px 0;
}

.calendar-container {
  min-width: 1200px;
  max-width: 100%;
}


</style>

