<template>
    <div class="register-container">
        <h2>Register</h2>
        <form @submit.prevent="UserRegister">
            <input v-model="formData.username" placeholder="Username" required />
            <input v-model="formData.password" type="password" placeholder="Password" required />
            <button type="submit">Sign Up</button>
        </form>

        <div class="divider">
            <span>OR</span>
        </div>

        <div class="sso-buttons">
          <button type="button" class="google-btn" @click="handleGoogleLogin">
            <img src="https://icon.icepanel.io/Technology/svg/Google.svg" alt="Google Logo" style="height: 20px;">
              <span>Sign up with Google</span>
          </button>

          <button type="button" class="github-btn" @click="handleGithubLogin">
            <img src="https://icon.icepanel.io/Technology/png-shadow-512/GitHub.png" alt="GitHub Logo" style="height: 20px;">
            <span>Sign up with GitHub</span>
          </button>
        </div>

        <p v-if="successMessage" class="success">{{ successMessage }}</p>
        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    </div>
</template>

<script setup>
import api from '@/services/api';
import { ref, reactive, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const errorMessage = ref('');
const successMessage = ref('');

const formData = reactive({
    username: '',
    password: ''
})

// Google SSO Token from url
onMounted(() => {

    if(localStorage.getItem('user_token')) {
        router.push('/home');
        return;
    }

    const urlToken = route.query.token;
    if (urlToken) {
        localStorage.setItem('user_token', urlToken);
        window.history.replaceState({}, document.title, window.location.pathname);
        router.push('/home');
    }
});

const UserRegister = async () => {
    try {
        await api.post('/register', formData);
        successMessage.value = "Registration Success";
        errorMessage.value = '';
        setTimeout(() => {
            router.push('/login');
        }, 500)

    } catch (error) {
        errorMessage.value = error.response?.data?.detail || "Registration Failed";
    }
}


const handleGoogleLogin = async () => {
    window.location.href = `${api.defaults.baseURL}/google/login`;
};

const handleGithubLogin = async () => {
    window.location.href = `${api.defaults.baseURL}/github/login`;
};

</script>

<style scoped>
.register-container {
    max-width: 400px;
    margin: 10vh auto;
    padding: 2.5rem;
    background-color: #ffffff;
    border-radius: 12px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    text-align: center;
    animation: fadeIn 0.5s ease-out;
}

h2 {
    margin-bottom: 2rem;
    color: #2c3e50;
    font-size: 1.8rem;
    font-weight: 600;
}

form {
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
}

input {
    padding: 12px 16px;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    font-size: 1rem;
    transition: all 0.3s ease;
    outline: none;
}

input:focus {
    border-color: #67c23a;
    /* Green focus for registration */
    box-shadow: 0 0 0 2px rgba(103, 194, 58, 0.2);
}

button {
    padding: 12px;
    background-color: #67c23a;
    /* Success Green */
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.3s ease, transform 0.1s ease;
}

button:hover {
    background-color: #85ce61;
}

button:active {
    transform: scale(0.98);
}

.success {
    margin-top: 1.5rem;
    color: #67c23a;
    background-color: #f0f9eb;
    padding: 10px;
    border-radius: 6px;
    font-size: 0.9rem;
    border: 1px solid #e1f3d8;
}

.error {
    margin-top: 1.5rem;
    color: #f56c6c;
    background-color: #fef0f0;
    padding: 10px;
    border-radius: 6px;
    font-size: 0.9rem;
    border: 1px solid #fde2e2;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}
</style>
