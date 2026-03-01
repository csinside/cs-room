<!-- <script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from "vue-router";
import {useAuth} from '@/services/useAuth';
import api from '@/services/api';
const {fetchProfile, logout} = useAuth();

const router = useRouter();
const cmuForm = ref({cmu_email : ""});
const otpForm = ref({otp : "", otpToken: ""});
const otp = ref("");
const otpToken = ref("");

const loading = ref(false);
const otpSent = ref(false);
const error_message = ref("");

const handleRequestOTP = async () => {
  loading.value = true;
  error_message.value = "";
  try {
    const response = await api.post("/auth/request-otp", {"cmu_email" : cmuForm.value.cmu_email});
    otpSent.value = true;
    otpToken.value = response.data.otpToken;
  } catch (error) {
    console.error("Fail to sent OTP:", error.response?.data || error.message);
    error_message.value = error.response?.data || error.message;
  }
  finally{
    loading.value = false;
  }
}

const handleVerify = async () => {
  error_message.value = "";
  try {
    const response = await api.post("/auth/verity-otp", {"otp" : otp.value, "otpToken" : otpToken.value })
    await fetchProfile();
    error_message.value = response.data;
    window.location.href = "/dashboard";
    //await router.push("/dashboard");

  } catch (error) {
    console.error("Verification failed:", error.response?.data || error.message);
    error_message.value = error.response?.data || error.message;
  }
}

onMounted(() => {fetchProfile();})
</script>

<template>
  <div class="d-flex justify-content-center p-4 bg-light min-vh-100">
    <div class="mb-2">

      <template v-if="!otpSent">
          <h2>Enter CMU Email</h2>
        <form @submit.prevent="handleRequestOTP" class="cmu_email-form">
          <input v-model="cmuForm.cmu_email" type="email" required pattern="^[a-zA-Z0-9._%+\-]+@cmu\.ac\.th$" placeholder="john_d@cmu.ac.th">
          <button type="submit" class="btn-signup btn-text" :disabled="loading"> {{ loading ? "Sending... OTP" : "Send OTP" }} </button>
          <div v-if="error_message" class="error-message">{{ error_message }}</div>
        </form>
      </template>
      <template v-else>
          <h2>enter OTP</h2>
        <form @submit.prevent="handleVerify" class="otp-form">
          <input v-model="otp" type="text" required placeholder="xxxxxx">
          <button type="submit" class="btn-signup btn-text" :disabled="loading"> {{ loading ? "Submit..." : "Submit" }} </button>
          
          <div v-if="error_message" class="error-message">{{ error_message }}</div>
        </form>
      </template>
      <img src="@/assets/duck.png" alt="Duck">
    </div>
  </div>

</template> -->
<script setup>
import { ref, computed, onMounted, nextTick } from 'vue';
import { useRouter } from "vue-router";
import { useAuth } from '@/services/useAuth';
import api from '@/services/api';

const { fetchProfile, logout } = useAuth();
const router = useRouter();

const cmuForm = ref({ cmu_email: "" });
const otpForm = ref({ otp: "", otpToken: "" });
const otpToken = ref("");

// Array to handle the 6 individual OTP input boxes
const otpArray = ref(['', '', '', '', '', '']);
const inputRefs = ref([]);

const loading = ref(false);
const otpSent = ref(false);
const error_message = ref("");

const handleRequestOTP = async () => {
  if (!cmuForm.value.cmu_email) return;
  
  loading.value = true;
  error_message.value = "";
  try {
    const response = await api.post("/auth/request-otp", { "cmu_email": cmuForm.value.cmu_email });
    otpSent.value = true;
    otpToken.value = response.data.otpToken;
    
    // Auto-focus the first OTP input after switching views
    await nextTick();
    if (inputRefs.value[0]) inputRefs.value[0].focus();
    
  } catch (error) {
    console.error("Fail to sent OTP:", error.response?.data || error.message);
    error_message.value = error.response?.data?.detail || error.message;
  } finally {
    loading.value = false;
  }
};

const handleVerify = async () => {
  error_message.value = "";
  const finalOtp = otpArray.value.join('');
  
  if (finalOtp.length < 6) {
    error_message.value = "Please enter the complete 6-digit code.";
    return;
  }

  loading.value = true;
  try {
    const response = await api.post("/auth/verity-otp", { "otp": finalOtp, "otpToken": otpToken.value });
    await fetchProfile();
    // error_message.value = response.data;
    window.location.href = "/dashboard";
    // await router.push("/dashboard");

  } catch (error) {
    console.error("Verification failed:", error.response?.data || error.message);
    error_message.value = error.response?.data?.detail || error.message;
    // Clear inputs on failure for easy re-typing
    otpArray.value = ['', '', '', '', '', ''];
    if (inputRefs.value[0]) inputRefs.value[0].focus();
  } finally {
    loading.value = true;
  }
};

// Handlers for the split OTP inputs (Auto-advance and Backspace)
const handleOtpInput = (index, event) => {
  const value = event.target.value;
  // Only keep the last entered character to prevent multiple numbers in one box
  if (value) {
    otpArray.value[index] = value.substring(value.length - 1);
    if (index < 5) {
      inputRefs.value[index + 1].focus();
    }
  }
};

const handleOtpKeydown = (index, event) => {
  if (event.key === 'Backspace' && !otpArray.value[index] && index > 0) {
    inputRefs.value[index - 1].focus();
  } else if (event.key === 'Enter') {
    handleVerify();
  }
};

const resetToEmail = () => {
  otpSent.value = false;
  otpArray.value = ['', '', '', '', '', ''];
  error_message.value = "";
};

onMounted(() => {
  fetchProfile();
});
</script>

<template>
  <div class="auth-page-container min-vh-100 d-flex align-items-center justify-content-center">
    
    <div class="auth-wrapper shadow-lg rounded-4 overflow-hidden">
      <div class="row g-0 h-100">
        
        <div class="col-md-6 auth-brand-side text-white d-flex flex-column justify-content-center p-5 position-relative overflow-hidden">
          <div class="brand-content position-relative" style="z-index: 2;">
            <div class="brand-line mb-5"></div>
            <h1 class="display-4 fw-bold mb-3">OTP Verification</h1>
            <p class="fs-5 opacity-75 mb-5">Secure access to your CMU account.</p>
            
            <div class="text-center mt-4">
              <img src="@/assets/duck.png" alt="Duck Mascot" class="img-fluid" style="max-width: 180px; opacity: 0.9; transform: rotate(-5deg);">
            </div>
          </div>
          <div class="bg-circle bg-circle-1"></div>
          <div class="bg-circle bg-circle-2"></div>
        </div>

        <div class="col-md-6 auth-form-side bg-white p-5 d-flex flex-column justify-content-center">
          <transition name="fade" mode="out-in">
            <div v-if="!otpSent" key="email-step" class="text-center w-100">
              <div class="justify-content-center d-flex mb-4">
                <img src="@/assets/CMU-icon.png" alt="CMU Icon" class="img-fluid" style="max-width: 160px; margin-top: -10px;">
              </div>
              
              <!-- <h3 class="fw-bold text-mute mb-2" style="color: #4c67eb;">Authentication</h3> -->
              <p class="text-secondary mb-4 small" style="font-size: 16px;">Enter your CMU email address to receive a verification code.</p>

              <form @submit.prevent="handleRequestOTP" class="text-start">
                <div class="mb-4">
                  <label class="form-label fw-semibold text-secondary small" style="font-size: 16px;">CMU Email Address</label>
                  <div class="input-group custom-input-group">
                    <span class="input-group-text bg-white border-0 text-secondary">
                      <i class="fas fa-envelope"></i>
                    </span>
                    <input 
                      v-model="cmuForm.cmu_email" 
                      type="email" 
                      class="form-control form-control-lg text-dark border-0 ps-0 shadow-none" 
                      required 
                      pattern="^[a-zA-Z0-9._%+\-]+@cmu\.ac\.th$" 
                      placeholder="john_doe@cmu.ac.th"
                      :disabled="loading"
                    >
                  </div>
                </div>

                <div v-if="error_message" class="alert alert-danger py-3 small border-0 text-center mb-4 rounded-3">
                  <i class="fas fa-exclamation-circle me-1"></i> {{ error_message }}
                </div>

                <button type="submit" class="btn btn-primary w-100 fw-bold rounded-3 shadow-sm auth-btn py-2" style="font-size: 16px; background-color: #4c67eb;" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                  {{ loading ? "Sending Code..." : "Send OTP Code" }}
                </button>
              </form>
            </div>

            <div v-else key="otp-step" class="text-center w-100">
              <div class="mx-auto mb-4 justify-content-center d-flex">
                 <img src="@/assets/Outlook-icon.png" alt="Verify Icon" class="img-fluid" style="max-width: 60px;">
              </div>
              
              <h3 class="fw-bold text-muted mb-2">Enter OTP Code</h3>
              <p class="text-muted mb-4 small" style="font-size: 16px;">
                A 6-digit authentication code has been sent to <br>
                <span class="fw-bold" style="font-size: 16px; color: #4c67eb;">{{ cmuForm.cmu_email }}</span>
              </p>

              <form @submit.prevent="handleVerify">
                <div class="d-flex justify-content-center gap-2 mb-4">
                  <input 
                    v-for="(digit, index) in otpArray" 
                    :key="index"
                    :ref="el => inputRefs[index] = el"
                    v-model="otpArray[index]"
                    type="text" 
                    class="form-control otp-input text-center fw-bold fs-4 shadow-sm"
                    maxlength="1"
                    @input="handleOtpInput(index, $event)"
                    @keydown="handleOtpKeydown(index, $event)"
                    :disabled="loading"
                  >
                </div>

                <div v-if="error_message" class="alert alert-danger py-2 small border-0 text-center mb-4 rounded-3">
                  <i class="fas fa-exclamation-circle me-1"></i> {{ error_message }}
                </div>

                <button type="submit" class="btn btn-primary btn-lg w-100 fw-bold rounded-3 shadow-sm auth-btn mb-3" style="font-size: 16px;" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"  role="status" aria-hidden="true"></span>
                  {{ loading ? "Verifying..." : "Verify OTP" }}
                </button>

                <div class="d-flex justify-content-between align-items-center mt-3">
                  <button type="button" class="btn btn-link text-decoration-none text-muted small p-0" @click="resetToEmail" :disabled="loading">
                    <i class="fas fa-arrow-left me-1"></i> Change Email
                  </button>
                  <button type="button" class="btn btn-link text-decoration-none small fw-bold p-0" style="color: #4c67eb;" @click="handleRequestOTP" :disabled="loading">
                    Resend Code
                  </button>
                </div>
              </form>
            </div>
          </transition>
          
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page-container {
  background-color: #f4f6fc;
}

.auth-wrapper {
  max-width: 900px;
  width: 100%;
  min-height: 550px;
  background: white;
  margin: 20px;
}

/* Left Side Styling */
.auth-brand-side {
  background-color: #4C67EB;
}

.brand-line {
  width: 60px;
  height: 6px;
  background-color: white;
  border-radius: 10px;
}

.bg-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
}

.bg-circle-1 {
  width: 300px;
  height: 300px;
  top: -100px;
  right: -100px;
}

.bg-circle-2 {
  width: 400px;
  height: 400px;
  bottom: -150px;
  left: -150px;
}

/* Right Side Styling */
.icon-circle {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.form-control-lg {
  font-size: 1rem;
  padding: 0.8rem 1rem;
}

.custom-input-group {
  border: 1px solid #dee2e6;
  border-radius: 0.5rem;
  overflow: hidden;
  transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
}

.custom-input-group:focus-within {
  border-color: #4C67EB;
  box-shadow: 0 0 0 3px rgba(76, 103, 235, 0.15);
}

/* OTP Input Boxes */
.otp-input {
  width: 50px;
  height: 60px;
  border-radius: 12px;
  border: 2px solid #e2e8f0;
  color: #4C67EB;
  transition: all 0.2s;
  background-color: #f8f9fa;
}

.otp-input:focus {
  border-color: #4C67EB;
  background-color: white;
  transform: translateY(-2px);
  box-shadow: 0 0 0 3px rgba(76, 103, 235, 0.15);
}

.auth-btn {
  background-color: #4C67EB;
  border-color: #4C67EB;
  transition: all 0.3s ease;
}

.auth-btn:hover:not(:disabled) {
  background-color: #3a53d1;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(76, 103, 235, 0.3) !important;
}

/* Animations */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .auth-brand-side {
    padding: 3rem 2rem !important;
    text-align: center;
  }
  .brand-line {
    margin: 0 auto 1.5rem auto;
  }
  .auth-form-side {
    padding: 2rem !important;
  }
  .otp-input {
    width: 40px;
    height: 50px;
    font-size: 1.25rem !important;
  }
}
</style>