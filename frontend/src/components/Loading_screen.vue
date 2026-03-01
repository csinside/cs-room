<template>
  <div v-if="isLoading" class="loading-overlay">
    <div :class="animationClass">
      <img src="../assets/duck.png" alt="Duck Icon" class="duck-icon" />
    </div>
    <p class="loading-text">{{ message }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  isLoading: {
    type: Boolean,
    default: false,
  },
  message: {
    type: String,
    default: "Loading...",
  },
  size: {
    type: [String, Number],
    default: 200,
  },
  speed: {
    type: String,
    default: "0.6s",
  },
  mode: {
    type: String,
    default: 'bounce', 
  }
});

const formattedSize = computed(() => {
  return typeof props.size === 'number' ? `${props.size}px` : props.size;
});

const animationClass = computed(() => {
  return props.mode === 'bounce' ? 'bouncing-duck' : 'spinning-duck';
});
</script>

<style scoped>
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  min-height: 400px; 
  background-color: rgba(255, 255, 255, 0.7);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 100; 
  border-radius: 20px;
}

.bouncing-duck {
  animation: bounce v-bind(speed) infinite alternate cubic-bezier(0.5, 0.05, 1, 0.5);
  margin-bottom: 30px;
}

@keyframes bounce {
  0% { transform: translateY(0); }
  100% { transform: translateY(-150px); } /* Adjust height as needed */
}
.spinning-duck {
  animation: spin v-bind(speed) linear infinite;
  margin-bottom: 30px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.duck-icon {
  width: v-bind(formattedSize); 
  height: v-bind(formattedSize); 
  object-fit: contain;
  filter: drop-shadow(0 0 15px rgba(255, 255, 255, 0.4));
}

.loading-text {
  color: #3b6bdc;
  font-size: 1.4rem; 
  font-weight: 700;
}
</style>