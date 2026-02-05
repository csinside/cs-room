<template>
    <div class="login-container">
        <h2>Login</h2>
        <form @submit.prevent="handleLogin">
            <input v-model="formData.username" type="text" placeholder="Username" required />
            <input v-model="formData.password" type="password" placeholder="Password" required />

            <button type="submit" :disabled="loading">
                {{ loading ? 'Logging in...' : 'Login' }}
            </button>
        </form>

        <div class="divider">
            <span>OR</span>
        </div>
        <div class="sso-buttons">
          <button type="button" class="google-btn" @click="handleGoogleLogin">
            <img src="https://icon.icepanel.io/Technology/svg/Google.svg" alt="Google Logo" style="height: 20px;">
              <span>Login with Google</span>
          </button>

          <button type="button" class="github-btn" @click="handleGithubLogin">
            <img src="https://icon.icepanel.io/Technology/png-shadow-512/GitHub.png" alt="GitHub Logo" style="height: 20px;">
            <span>Login with GitHub</span>
          </button>
        </div>

        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '@/services/api';

const router = useRouter();
const route = useRoute();
const loading = ref(false);
const errorMessage = ref('');

const formData = reactive({
    username: '',
    password: ''
});

// SSO Token from url & backward prevent
onMounted(() => {
    // prevent already login 
    if(localStorage.getItem('user_token')) {
        router.push('/home');
        return;
    }

    // If the URL looks like: /login?token=eyJhbG...
    const urlToken = route.query.token;

    if (urlToken) {
        // Perform the exact same steps as handleLogin success
        localStorage.setItem('user_token', urlToken);
        
        // Optional: Clean the URL so the token doesn't linger
        window.history.replaceState({}, document.title, window.location.pathname);
        
        router.push('/home');
    }
});

const handleLogin = async () => {
    loading.value = true;
    errorMessage.value = '';

    try {
        const params = new URLSearchParams();
        params.append('username', formData.username);
        params.append('password', formData.password);

        const response = await api.post('/login', params, {
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
        });

        const token = response.data.access_token;
        localStorage.setItem('user_token', token);
        router.push('/home');

    } catch (error) {
        console.error("Login Error:", error.response?.data);
        errorMessage.value = error.response?.data?.detail || "Invalid credentials";
    } finally {
        loading.value = false;
    }
};

const handleGoogleLogin = async () => {
    // can't use axios
    window.location.href = `${api.defaults.baseURL}/google/login`;
};

const handleGithubLogin = async () => {
    window.location.href = `${api.defaults.baseURL}/github/login`;
};

</script>

<style scoped>
/* Center the entire container on the screen */
.login-container {
    max-width: 400px;
    margin: 10vh auto;
    padding: 2.5rem;
    background-color: #ffffff;
    border-radius: 12px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    text-align: center;
}

h2 {
    margin-bottom: 2rem;
    color: #2c3e50;
    font-size: 1.8rem;
    font-weight: 600;
}

/* Stack inputs and button vertically */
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
    border-color: #409eff;
    box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

button {
    padding: 12px;
    background-color: #409eff;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.3s ease, transform 0.1s ease;
}

button:hover:not(:disabled) {
    background-color: #66b1ff;
}

button:active:not(:disabled) {
    transform: scale(0.98);
}

button:disabled {
    background-color: #a0cfff;
    cursor: not-allowed;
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

/* Simple fade-in animation */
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

.login-container {
    animation: fadeIn 0.5s ease-out;
}
</style>
