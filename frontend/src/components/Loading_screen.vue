<template>
  <div v-if="isLoading" class="loading-overlay">
    <div class="duck-container">
      <img src="../assets/duck-body.png" alt="Duck Body" class="duck-body" />
      
      <img src="../assets/duck-face.png" alt="Duck Face" class="duck-face" />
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
    default: "4s", // Slower duration for a calm spin + zoom
  }
});

const formattedSize = computed(() => {
  return typeof props.size === 'number' ? `${props.size}px` : props.size;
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
  /* background-color: #ffffff; */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 100; 
  border-radius: 20px;
}

/* Container to stack the two images */
.duck-container {
  position: relative;
  width: v-bind(formattedSize); 
  height: v-bind(formattedSize); 
  margin-bottom: 30px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.duck-body {
  position: absolute;
  width: 100%;
  height: 100%;
  object-fit: contain;
  /* Applies the custom spin and zoom animation */
  animation: spinAndZoom v-bind(speed) ease-in-out infinite;
}

.duck-face {
  position: absolute;
  width: 100%;
  height: 100%;
  object-fit: contain;
  z-index: 2; /* Ensures the face is layered on top of the body */
  /* No animation applied so it stays completely still */
}

/* Keyframes combining rotation and scaling (zoom) */
@keyframes spinAndZoom {
  0% { 
    transform: rotate(0deg) scale(1); 
  }
  25% { 
    transform: rotate(90deg) scale(1.15); /* Slight zoom at quarter turn */
  }
  50% { 
    transform: rotate(180deg) scale(1); /* Zooms in slightly halfway through */
  }
  75% { 
    transform: rotate(270deg) scale(1.15); /* Slight zoom at three-quarter turn */
  }
  100% { 
    transform: rotate(360deg) scale(1); /* Zooms back out to original size */
  }
}

.loading-text {
  color: #3b6bdc;
  font-size: 1.4rem; 
  font-weight: 700;
  animation: pulseText 2s ease-in-out infinite; /* Optional soft text pulse to match */
}

/* Optional soft fading for text */
@keyframes pulseText {
  0%, 100% { opacity: 0.7; }
  50% { opacity: 1; }
}
</style>