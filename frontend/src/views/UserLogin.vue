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

        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const router = useRouter();
const loading = ref(false);
const errorMessage = ref('');

const formData = reactive({
    username: '',
    password: ''
});

const handleLogin = async () => {
    loading.value = true;
    errorMessage.value = '';

    try {
        const params = new URLSearchParams();
        params.append('username', formData.username);
        params.append('password', formData.password);

        const response = await axios.post('http://localhost:8000/token', params, {
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
        });

        const token = response.data.access_token;
        localStorage.setItem('user_token', token);
        router.push('/');

    } catch (error) {
        console.error("Login Error:", error.response?.data);
        errorMessage.value = error.response?.data?.detail || "Invalid credentials";
    } finally {
        loading.value = false;
    }
};
</script>