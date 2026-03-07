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
      <h1 class="fw-bold text-primary mb-4">
        {{ is_edit_mode ? "Edit Room" : "Create New Room" }}
      </h1>

      <div class="card main-card border-0 shadow-sm p-4 p-md-5">
        <div class="row g-5">
          <div class="col-12 col-lg-5">
            <h5 class="section-title mb-3">
              <i class="fas fa-folder-plus me-2"></i>Upload room photo
              <span v-if="errors.images" class="text-red-500 text-sm">
                {{ errors.images }}
              </span>
            </h5>

            <div
              class="upload-zone d-flex flex-column justify-content-center align-items-center mb-3"
              :class="{ 'border border-danger': errors.images }"
            >
              <div class="icon-circle mb-3">
                <i class="fas fa-cloud-upload-alt text-white"></i>
              </div>
              <h6 class="fw-bold mb-1">Click or drag images to upload</h6>
              <small class="text-muted"
                >PNG, JPG or JPEG (Max. 2MB per file)</small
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
                v-for="(file, index) in is_edit_mode
                  ? existedFile
                  : uploadedFiles"
                :key="index"
                class="file-item d-flex align-items-center px-3 py-2"
              >
                <button
                  class="btn delete-file-btn me-3"
                  @click="removeFile(index, file)"
                >
                  <i class="fas fa-times"></i>
                </button>

                <span class="text-secondary text-truncate">{{
                  typeof file === "string" ? file : file.name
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

                  <div class="dropdown w-100">
                    <button
                      class="btn w-100 text-start d-flex justify-content-between align-items-center"
                      :class="[
                        'form-control custom-input',
                        errors.type ? 'border border-danger' : 'border-0',
                        !form.type ? 'text-muted' : 'text-dark',
                      ]"
                      type="button"
                      data-bs-toggle="dropdown"
                      aria-expanded="false"
                    >
                      <span>{{ form.type || "Type" }}</span>
                      <i
                        class="fas fa-chevron-down text-muted"
                        style="font-size: 0.8rem"
                      ></i>
                    </button>

                    <ul
                      class="dropdown-menu w-100 shadow-lg border-0 mt-2 rounded-4 p-2"
                    >
                      <li>
                        <a
                          class="dropdown-item rounded px-3 py-2"
                          href="#"
                          @click.prevent="selectRoomType('Lecture')"
                        >
                          Lecture
                        </a>
                      </li>
                      <li>
                        <a
                          class="dropdown-item rounded px-3 py-2"
                          href="#"
                          @click.prevent="selectRoomType('Laboratory')"
                        >
                          Laboratory
                        </a>
                      </li>
                      <li>
                        <a
                          class="dropdown-item rounded px-3 py-2"
                          href="#"
                          @click.prevent="selectRoomType('Meeting')"
                        >
                          Meeting
                        </a>
                      </li>
                      <li>
                        <a
                          class="dropdown-item rounded px-3 py-2"
                          href="#"
                          @click.prevent="selectRoomType('Studio')"
                        >
                          Studio
                        </a>
                      </li>
                    </ul>
                  </div>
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
                  class="btn btn-secondary custom-btn-secondary flex-grow-0 px-5"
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

    <!-- Success Modal -->
    <PopUpAlert
      :visible="showSuccessModal"
      title="SUCCESS!"
      :message="successMessage"
      icon="fas fa-check"
      iconWrapperClass="success-bg"
      closeButtonClass="success-btn"
      closeText="Close"
      @close="closeSuccessModal"
    />

    <PopUpAlert
      :visible="showErrorModal"
      title="UPDATE FAILED"
      :message="errorMessage"
      icon="fas fa-exclamation-triangle"
      iconWrapperClass="delete-bg"
      closeButtonClass="btn-delete"
      closeText="Close"
      @close="closeErrorModal"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import api from "@/services/api";
import { useRoute, useRouter } from "vue-router";
import LoadingScreen from "@/components/Loading_screen.vue";
import PopUpAlert from "@/components/pop_up_alert.vue";

const isLoading = ref(false);

const route = useRoute();
const router = useRouter();
const room_name = route.params.id;
const targetFilesList = ref([]);
const hasNewFilesToAdd = ref(false);

const uploadedFiles = ref([]);
const newFilesToUpload = ref([]);
const existedFile = ref([]);

const form = ref({
  name: "",
  type: "",
  capacity: "",
  floor: "",
  details: "",
});

const errors = ref({}); // เพิ่มตัวแปรสำหรับเก็บ Error

const selectRoomType = (selectedType) => {
  form.value.type = selectedType;
  errors.value.type = ""; // เคลียร์ Error กรอบแดง
};

const is_edit_mode = computed(() => !!route.params.id);

const showSuccessModal = ref(false);
const successMessage = ref("");

const showErrorModal = ref(false);
const errorMessage = ref("");

const closeSuccessModal = () => {
  showSuccessModal.value = false;
  router.push("/dashboard");
};

const closeErrorModal = () => {
  showErrorModal.value = false;
};
const fetchingExistFile = async () => {
  try {
    const response = await api.get(
      `/room/get_all_images/${room_name}?name_only=true`,
    );
    existedFile.value = response.data;
  } catch {}
};

// --- ฟังก์ชันดึงข้อมูลจาก API ---
const fetchRoomData = async () => {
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
    fetchingExistFile();
  }
});

const removeFile = (index, file) => {
  if (is_edit_mode.value) {
    if (typeof file === "string") {
      existedFile.value.splice(index, 1);
      targetFilesList.value.push(file);
    } else {
      const newFileIndex = newFilesToUpload.value.indexOf(file);
      if (newFileIndex > -1) newFilesToUpload.value.splice(newFileIndex, 1);
      existedFile.value.splice(index, 1);
    }
  } else {
    uploadedFiles.value.splice(index, 1);
  }
};

const confirmRemoveFile = async () => {
  try {
    const deletion = targetFilesList.value.map(async (fileName) => {
      try {
        console.log(fileName);
        await api.delete(`/room/delete_image`, {
          params: {
            room_name: room_name,
            image_name: fileName,
          },
        });
        console.log(`Successfully deleted: ${fileName}`);
      } catch (err) {
        console.error(`Failed to delete ${fileName}:`, err);
        throw err;
      }
    });
    await Promise.all(deletion);
    targetFilesList.value = [];
  } catch (error) {
    alert("Some images could not be deleted. Check console for details.");
  }
};

const handleFileUpload = (event) => {
  const files = Array.from(event.target.files);
  const maxSizeBytes = 2 * 1024 * 1024; // 2MB ในหน่วย Bytes
  const validFiles = [];
  let hasError = false;

  // วนลูปเช็คไฟล์แต่ละตัว
  files.forEach((file) => {
    if (file.size > maxSizeBytes) {
      hasError = true;
    } else {
      validFiles.push(file);
    }
  });

  // ถ้ามีไฟล์ที่ใหญ่เกินไป ให้แจ้ง Error
  if (hasError) {
    errors.value.images = "* Some files are larger than 2MB and were skipped.";
  } else {
    // ถ้าผ่านหมด ให้ล้าง Error เดิมทิ้ง
    errors.value.images = "";
  }

  // นำเฉพาะไฟล์ที่ขนาดผ่านเกณฑ์ไปใช้งานต่อ
  if (validFiles.length > 0) {
    if (is_edit_mode.value) {
      hasNewFilesToAdd.value = true;
      newFilesToUpload.value.push(...validFiles);
      existedFile.value.push(...validFiles);
    } else {
      uploadedFiles.value.push(...validFiles);
    }
  }

  // รีเซ็ตค่าของ input file เผื่อกรณีที่ผู้ใช้เลือกลบไฟล์แล้วอยากอัปโหลดไฟล์ชื่อเดิมใหม่
  event.target.value = "";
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

  const hasImages = is_edit_mode.value
    ? existedFile.value.length > 0
    : uploadedFiles.value.length > 0;

  if (!hasImages) {
    errors.value.images = "* Require at least 1 image";
  }

  // ถ้าไม่มีคีย์ใดๆ ใน Object errors เลย แสดงว่าผ่าน
  return Object.keys(errors.value).length === 0;
};

const handleSubmit = async () => {
  // ตรวจสอบข้อมูลก่อน ถ้าไม่ผ่านให้หยุดการทำงานทันที
  if (!validateForm()) return;

  isLoading.value = true;

  if (is_edit_mode.value) {
    try {
      const response = await api.post(`/admin/edit/${route.params.id}`, {
        room_name: form.value.name,
        capacity: form.value.capacity,
        type: form.value.type,
        description: form.value.details,
      });

      if (
        response.status >= 200 &&
        response.status < 300 &&
        hasNewFilesToAdd.value
      ) {
        if (newFilesToUpload.value.length > 0) {
          const createdRoomName = form.value.name.trim().toUpperCase();
          const formData = new FormData();
          newFilesToUpload.value.forEach((file) => {
            formData.append("upload_images", file);
          });
          await api.post(`/admin/add_images/${createdRoomName}`, formData, {
            headers: { "Content-Type": "multipart/form-data" },
          });
        }
      }
      await confirmRemoveFile();
      successMessage.value = `Update ${form.value.type} Room ${form.value.name}`;
      showSuccessModal.value = true;
    } catch (error) {
      console.error("Failed to update room:", error);
      errorMessage.value = "Update failed. Room currently in use or reserved.";
      showErrorModal.value = true;
    } finally {
      isLoading.value = false;
    }
  } else {
    try {
      targetFilesList.value = [];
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
        errorMessage.value =
          "Room name already exists. Please choose a different name.";
        showErrorModal.value = true;
      }
    } catch (error) {
      console.error("Failed to create room:", error);
      errorMessage.value =
        "Failed to create room. Please check if the room name already exists.";
      showErrorModal.value = true;
    } finally {
      isLoading.value = false;
    }
  }
  hasNewFilesToAdd.value = false;
  isLoading.value = false;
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
.file-list {
  max-height: 240px;
  overflow-y: auto;
}
.file-list::-webkit-scrollbar {
  width: 6px;
}
.file-list::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 10px;
}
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

/* Custom Dropdown Items */
.dropdown-menu .dropdown-item {
  transition: background-color 0.2s;
  color: #334155;
  font-weight: 500;
}

.dropdown-menu .dropdown-item:active,
.dropdown-menu .dropdown-item:focus {
  background-color: #eff6ff !important; /* พื้นหลังสีฟ้าอ่อนตอนกด */
  color: #4361ee !important; /* ตัวหนังสือสีน้ำเงินตอนกด */
}

.dropdown-menu .dropdown-item:hover {
  background-color: #f1f5f9 !important; /* พื้นหลังสีเทาอ่อนตอนชี้ */
}

/* ลบกรอบสีฟ้าตอนคลิกปุ่ม Dropdown */
.dropdown-toggle:focus {
  box-shadow: 0 0 0 3px rgba(67, 97, 238, 0.15) !important;
}
</style>
