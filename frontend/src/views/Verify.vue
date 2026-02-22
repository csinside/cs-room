<script setup>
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
          <h2>enter cmu email</h2>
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
          <!-- TODO: add resend otp feature -->
          <div v-if="error_message" class="error-message">{{ error_message }}</div>
        </form>
      </template>

    </div>
  </div>

</template>
