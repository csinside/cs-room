<template>
    <div class="register-container">
        <h2>Register</h2>
        <form @submit.prevent="UserRegister">
            <input v-model="formData.username" placeholder="Username" required />
            <input v-model="formData.password" type="password" placeholder="Password" required />
            <button type="submit">Sign Up</button>
        </form>

        <p v-if="successMessage" class="success">{{ successMessage }}</p>
        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
    </div>
</template>

<script setup>
import axios from 'axios';
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const errorMessage = ref('');
const successMessage = ref('');

const formData = reactive({
    username: '',
    password: ''
})

const UserRegister = async () => {
    try {
        await axios.post('http://localhost:8000/register', formData);
        successMessage.value = "Registration Success";
        router.push('/login');

    } catch (error) {
        errorMessage.value = error.response?.data?.detail || "Registration Failed";
    }
}

</script>