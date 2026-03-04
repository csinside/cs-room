<template>
  <div v-if="visible" class="custom-modal-overlay" @click.self="$emit('close')">
    <div class="custom-modal-content animate-pop">
      <div class="modal-icon-wrapper" :class="iconWrapperClass">
        <i :class="icon"></i>
      </div>
      <h2 class="modal-title">{{ title }}</h2>
      <p class="modal-description">{{ message }}</p>

      <!-- Slot for custom content (e.g. list of items to delete) -->
      <slot></slot>

      <div v-if="mode === 'confirm'" class="d-flex gap-3 w-100">
        <button @click="$emit('close')" class="btn-modal-action btn-cancel">
          {{ cancelText }}
        </button>
        <button
          @click="$emit('confirm')"
          class="btn-modal-action"
          :class="confirmButtonClass"
        >
          {{ confirmText }}
        </button>
      </div>
      <button v-else @click="$emit('close')" class="btn-modal-action" :class="closeButtonClass">
        {{ closeText }}
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  visible: Boolean,
  title: String,
  message: String,
  icon: { type: String, default: "fas fa-times" },
  iconWrapperClass: { type: String, default: "" },
  mode: { type: String, default: "alert" }, // 'alert' or 'confirm'
  confirmText: { type: String, default: "Confirm" },
  cancelText: { type: String, default: "Cancel" },
  closeText: { type: String, default: "Close" },
  confirmButtonClass: { type: String, default: "btn-delete" },
  closeButtonClass: { type: String, default: "" },
});

defineEmits(["close", "confirm"]);
</script>

<style scoped>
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
  max-width: 450px;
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
  background-color: #e63946; /* Default Red */
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  position: absolute;
  top: -40px;
  left: 50%;
  transform: translateX(-50%);
  color: white;
  font-size: 40px;
}

.modal-icon-wrapper.delete-bg {
  background-color: #dc3545;
}

.modal-icon-wrapper.warning-bg {
  background-color: #ffc107;
}

.modal-icon-wrapper.success-bg {
  background-color: #55c02b;
}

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

.btn-modal-action {
  background-color: #e63946;
  color: white;
  border: none;
  border-radius: 10px;
  padding: 12px 0;
  font-weight: 700;
  text-transform: uppercase;
  font-size: 14px;
  width: 100%; /* Full width by default or flexed in confirm mode */
  transition: transform 0.2s, background-color 0.2s;
}

.btn-modal-action:hover {
  background-color: #d62839;
  transform: translateY(-2px);
}

.btn-modal-action:active {
  transform: translateY(0);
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

.btn-warning-action {
  background-color: #ffc107;
  color: #333;
}
.btn-warning-action:hover {
  background-color: #e0a800;
}

.success-btn {
  background-color: #55c02b;
}

.success-btn:hover {
  background-color: #46a322;
}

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
</style>