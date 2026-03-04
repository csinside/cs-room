<template>
  <div
    class="page-container d-flex flex-column justify-content-start align-items-center pt-5"
  >
    <LoadingScreen
      :isLoading="isLoading"
      message="Saving Data . . ."
      mode="spin"
      speed="4s"
    />
    <div>
      <h3 class="fw-bold text-primary mb-4">
        {{ is_edit_mode ? "Edit Room" : "Create New Room" }}
      </h3>

      <div class="card main-card border-0 shadow-sm p-4 p-md-5">
        <div class="row g-5">
          <div class="col-12 col-lg-5">
            <h5 class="section-title mb-3">
              <i class="fas fa-folder-plus me-2"></i>Upload room photo
            </h5>

            <div
              class="upload-zone d-flex flex-column justify-content-center align-items-center mb-3"
            >
              <div class="icon-circle mb-3">
                <i class="fas fa-cloud-upload-alt text-white"></i>
              </div>
              <h6 class="fw-bold mb-1">Click or drag images to upload</h6>
              <small class="text-muted"
                >PNG, JPG or JPEG (Max. 10MB per file)</small
              >
              <input
                type="file"
                class="file-input"
                multiple
                accept="image/png, image/jpeg, image/jpg"
                @change="handleFileUpload"
              />
            </div>

            <div class="file-list d-flex flex-column gap-2">
              <div
                v-for="(file, index) in uploadedFiles"
                :key="index"
                class="file-item d-flex align-items-center px-3 py-2"
              >
                <button
                  class="btn delete-file-btn me-3"
                  @click="removeFile(index)"
                >
                  <i class="fas fa-times"></i>
                </button>

                <span class="text-secondary text-truncate">{{
                  file.name
                }}</span>
              </div>
            </div>
          </div>

          <div class="col-12 col-lg-7">
            <h5 class="section-title mb-3">
              <i class="fas fa-edit me-2"></i>Room details
            </h5>

            <form @submit.prevent="handleSubmit">
              <div class="row g-3">
                <div class="col-12 col-md-6">
                  <label class="form-label fw-semibold">
                    Room Name
                    <span v-if="errors.name" class="text-danger small ms-1">{{
                      errors.name
                    }}</span>
                  </label>
                  <input
                    type="text"
                    :class="[
                      'form-control custom-input',
                      errors.name ? 'border border-danger' : 'border-0',
                    ]"
                    placeholder="E.g. CSB100"
                    v-model="form.name"
                    @input="errors.name = ''"
                  />
                </div>

                <div class="col-12 col-md-6">
                  <label class="form-label fw-semibold">
                    Room Type
                    <span v-if="errors.type" class="text-danger small ms-1">{{
                      errors.type
                    }}</span>
                  </label>
                  <select
                    :class="[
                      'form-select custom-input text-muted select-dropdown',
                      errors.type ? 'border border-danger' : 'border-0',
                    ]"
                    v-model="form.type"
                    @change="errors.type = ''"
                  >
                    <option value="" disabled selected>Type</option>
                    <option value="Lecture">Lecture</option>
                    <option value="Laboratory">Laboratory</option>
                    <option value="Meeting">Meeting</option>
                    <option value="Studio">Studio</option>
                  </select>
                </div>

                <div class="col-12 col-md-6">
                  <label class="form-label fw-semibold">
                    Room Capacity
                    <span
                      v-if="errors.capacity"
                      class="text-danger small ms-1"
                      >{{ errors.capacity }}</span
                    >
                  </label>
                  <input
                    type="number"
                    :class="[
                      'form-control custom-input',
                      errors.capacity ? 'border border-danger' : 'border-0',
                    ]"
                    placeholder="50"
                    v-model="form.capacity"
                    min="1"
                    @input="errors.capacity = ''"
                  />
                </div>

                <div class="col-12 col-md-6">
                  <label class="form-label fw-semibold">Room Floor</label>
                  <input
                    type="text"
                    class="form-control custom-input text-muted border-0"
                    :value="get_floor_from_name(form.name)"
                    disabled
                    placeholder="Auto-generated from name"
                    style="background-color: #e9ecef; cursor: not-allowed"
                  />
                </div>

                <div class="col-12">
                  <label class="form-label fw-semibold">Room Details</label>
                  <textarea
                    class="form-control custom-input border-0"
                    rows="5"
                    v-model="form.details"
                    placeholder="Optional details about this room"
                  ></textarea>
                </div>
              </div>

              <div class="d-flex gap-3 mt-4">
                <button
                  type="button"
                  class="btn btn-secondary custom-btn-secondary flex-grow-0 px-4"
                  @click="goBack"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  class="btn btn-primary custom-btn-primary flex-grow-1"
                >
                  {{ is_edit_mode ? "Update Room" : "Create Room" }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <div
      v-if="showSuccessModal"
      class="custom-modal-overlay"
      @click.self="closeSuccessModal"
    >
      <div class="custom-modal-content animate-pop">
        <div class="modal-icon-wrapper success-bg">
          <i class="fas fa-check"></i>
        </div>
        <h2 class="modal-title">Success!</h2>
        <p class="modal-description">{{ successMessage }}</p>
        <button @click="closeSuccessModal" class="btn-modal-action success-btn">
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import api from "@/services/api";
import { useRoute, useRouter } from "vue-router";
import LoadingScreen from "@/components/Loading_screen.vue";

const isLoading = ref(false);

const route = useRoute();
const router = useRouter();

const uploadedFiles = ref([]);
const form = ref({
  name: "",
  type: "",
  capacity: "",
  floor: "",
  details: "",
});

const errors = ref({}); // เพิ่มตัวแปรสำหรับเก็บ Error

const is_edit_mode = computed(() => !!route.params.id);

const showSuccessModal = ref(false);
const successMessage = ref("");

const closeSuccessModal = () => {
  showSuccessModal.value = false;
  router.push("/dashboard");
};

// --- ฟังก์ชันดึงข้อมูลจาก API ---
const fetchRoomData = async () => {
  const room_name = route.params.id;
  try {
    const response = await api.get(`/room/?room_name=${room_name}`);

    if (!response.data || response.data.length === 0) {
      router.replace("/404");
      return;
    }

    const data = response.data[0];

    form.value = {
      name: data.room_name,
      type: data.type,
      capacity: data.capacity,
      floor: get_floor_from_name(data.room_name),
      details: data.description || "",
    };
  } catch (error) {
    console.error("Error fetching room:", error);
    router.replace("/404");
  }
};

const get_floor_from_name = (name) => {
  if (!name) return "";
  const match = name.match(/\d/);
  if (match) {
    const floor = match[0];
    const suffix =
      floor === "1" ? "st" : floor === "2" ? "nd" : floor === "3" ? "rd" : "th";
    return `${floor}${suffix} floor`;
  }
  return "";
};

// --- รันเมื่อโหลด Component ---
onMounted(() => {
  if (is_edit_mode.value) {
    fetchRoomData();
  }
});

const removeFile = (index) => {
  uploadedFiles.value.splice(index, 1);
};

const handleFileUpload = (event) => {
  const files = Array.from(event.target.files);
  uploadedFiles.value.push(...files);
};

const clearAll = () => {
  form.value = {
    name: "",
    type: "",
    capacity: "",
    floor: "",
    details: "",
  };
  uploadedFiles.value = [];
  errors.value = {}; // เคลียร์ Error ด้วย
};

const goBack = () => {
  router.push("/dashboard");
};

// --- ฟังก์ชัน Validate ฟอร์มก่อน Submit ---
const validateForm = () => {
  errors.value = {}; // เคลียร์ Error เก่าทิ้งก่อนตรวจใหม่

  if (!form.value.name.trim()) errors.value.name = "* Required";
  if (!form.value.type) errors.value.type = "* Required";
  if (!form.value.capacity || form.value.capacity <= 0)
    errors.value.capacity = "* Required";

  // ถ้าไม่มีคีย์ใดๆ ใน Object errors เลย แสดงว่าผ่าน
  return Object.keys(errors.value).length === 0;
};

const handleSubmit = async () => {
  // ตรวจสอบข้อมูลก่อน ถ้าไม่ผ่านให้หยุดการทำงานทันที
  if (!validateForm()) return;

  isLoading.value = true;

  if (is_edit_mode.value) {
    try {
      await api.post(`/admin/edit/${route.params.id}`, {
        room_name: form.value.name,
        capacity: form.value.capacity,
        type: form.value.type,
        description: form.value.details,
      });

      successMessage.value = `Update ${form.value.type} Room ${form.value.name}`;
      showSuccessModal.value = true;
    } catch (error) {
      console.error("Failed to update room:", error);
      alert("Update failed. Room currently in use or reserved.");
    } finally {
      isLoading.value = false;
    }
  } else {
    try {
      const response = await api.post("/admin/add_room", {
        room_name: form.value.name,
        capacity: form.value.capacity,
        type: form.value.type,
        description: form.value.details,
      });
      if (response.status >= 200 && response.status < 300) {
        if (uploadedFiles.value.length > 0) {
          const createdRoomName = form.value.name.trim().toUpperCase();
          const formData = new FormData();
          uploadedFiles.value.forEach((file) => {
            formData.append("upload_images", file);
          });
          await api.post(`/admin/add_images/${createdRoomName}`, formData, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        }
        successMessage.value = `Create ${form.value.type} Room ${form.value.name}`;
        showSuccessModal.value = true;
      }

      if (response.status === 400) {
        alert("Room name already exists. Please choose a different name."); // เพิ่มการแจ้งเตือนเมื่อชื่อห้องซ้ำ
      }

    } catch (error) {
      console.error("Failed to create room:", error);
      alert(
        "Failed to create room. Please check if the room name already exists.",
      );
    } finally {
      isLoading.value = false;
    }
  }
};
</script>
<style scoped>
/* Font Setup */
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap");

.page-container {
  font-family: "Inter", sans-serif;
  width: 100%;
  min-height: calc(100vh - 70px);
  background-color: #f5f5f5;
  display: flex;
  justify-content: center;
  overflow: hidden;
}

/* Tablet & Desktop Layout */
@media (min-width: 992px) {
  .page-container {
    padding-top: 80px;
    padding-left: 50px;
    padding-right: 50px;
  }
}

.main-card {
  background: #fff;
  border-radius: 12px;
  width: 100%;
  max-width: 1100px;
}

/* Typography Colors */
.text-primary {
  color: #4361ee !important; /* สีน้ำเงินหัวข้อ */
}

.section-title {
  color: #4361ee;
  font-weight: 600;
  font-size: 1.1rem;
}

/* Upload Zone Styles */
.upload-zone {
  border: 2px dashed #cbd5e1;
  border-radius: 12px;
  background-color: #f8fafc;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  position: relative;
  transition: all 0.3s ease;
}

.upload-zone:hover {
  background-color: #eff6ff;
  border-color: #4361ee;
}

.icon-circle {
  width: 50px;
  height: 50px;
  background-color: #dbeafe; /* สีฟ้าอ่อน */
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-circle i {
  color: #3b82f6 !important; /* ไอคอนสีฟ้าเข้ม */
  font-size: 24px;
}

.file-input {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

/* File List Styles */
.file-item {
  background-color: #f1f5f9;
  border-radius: 6px;
  font-size: 0.9rem;
}

/* Form Input Styles */
.form-label {
  font-weight: 500;
  color: #1e293b;
  margin-bottom: 6px;
}

.custom-input {
  background-color: #f1f5f9; /* สีพื้นหลัง input เทาอมฟ้า */
  border: 1px solid transparent;
  border-radius: 6px;
  padding: 10px 15px;
  color: #334155;
}

.select-dropdown:hover {
  cursor: pointer;
}

.custom-input:focus {
  background-color: #fff;
  border-color: #4361ee;
  box-shadow: 0 0 0 3px rgba(67, 97, 238, 0.15);
}

.custom-input::placeholder {
  color: #94a3b8;
}

/* Button Styles */
.custom-btn-primary {
  background-color: #4361ee;
  border-color: #4361ee;
  padding: 10px 24px;
  font-weight: 600;
  border-radius: 6px;
}

.custom-btn-primary:hover {
  background-color: #3a56d4;
}

.custom-btn-secondary {
  background-color: #cbd5e1;
  border-color: #cbd5e1;
  color: #475569;
  font-weight: 600;
  border-radius: 6px;
}

.custom-btn-secondary:hover {
  background-color: #94a3b8;
  border-color: #94a3b8;
  color: #fff;
}

.delete-file-btn {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background-color: #ff4d4f;
  color: white;
  border: none;

  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;

  transition: all 0.2s ease;
  font-size: 12px; /* ขนาดของกากบาท */
}

.delete-file-btn:hover {
  transform: scale(1.1);
}

/* Modal Styles */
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
  max-width: 350px;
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

.success-bg {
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
  color: white;
  border: none;
  border-radius: 10px;
  padding: 12px 40px;
  font-weight: 700;
  font-size: 15px;
  height: 45px;
  width: 100%;
  transition:
    transform 0.2s,
    background-color 0.2s;
}

.success-btn {
  background-color: #55c02b;
}

.success-btn:hover {
  background-color: #46a322;
  transform: translateY(-2px);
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
