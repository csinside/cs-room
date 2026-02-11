<template>
    <div class="home-container">
        <nav class="top-nav">
            <h1>CS Room Reservation</h1>
            <button @click="handleLogout" class="logout-btn">Logout</button>
        </nav>

        <main class="content">
            <div v-if="loading" class="loader">Verifying your session...</div>

            <div v-else-if="user" class="welcome-box">
                <h2>Welcome, {{ user.username }}!</h2>
            </div>

            <div v-else class="error-box">
                <p>Something went wrong. Please log in again.</p>
                <router-link to="/login">Back to Login</router-link>
            </div>
        </main>
    </div>
    <div class="reservation-box">
        <h3>Reserve a Room</h3>
        <form @submit.prevent="handleReservation">
            <div class="input-group">
                <label>Room Number</label>
                <input type="number" placeholder="e.g. 101" required />
            </div>
            <div class="input-group">
                <label>Date</label>
                <input type="datetime-local" required />
            </div>

            <div class="input-group">
                <label>Start</label>
                <input type="time" required />
            </div>

            <div class="input-group">
                <label>Start</label>
                <input type="time" required />
            </div>

            <button type="submit">
                Reserve
            </button>
        </form>
        <p v-if="resMessage" :class="resStatus">{{ resMessage }}</p>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/services/api';

const router = useRouter();
const user = ref(null);
const loading = ref(true);

onMounted(async () => {
    try {
        const response = await api.get('/users/me');
        user.value = response.data;
    } catch (error) {
        console.log("Auth Failed", error);
        router.push('/login');
    } finally {
        loading.value = false;
    }
});

const handleLogout = () => {
    localStorage.removeItem('user_token');
    router.push('/login');
};

const handleReservation = () => {

}

</script>

<style scoped>
.home-container {
    font-family: sans-serif;
}

.top-nav {
    display: flex;
    justify-content: space-between;
    padding: 1rem 2rem;
    background: #2c3e50;
    color: white;
}

.content {
    padding: 2rem;
    text-align: center;
}

.welcome-box {
    border: 1px solid #dddddd;
    padding: 2rem;
    border-radius: 12px;
    display: inline-block;
}

.logout-btn {
    background: #e74c3c;
    color: white;
    border: none;
    padding: 5px 15px;
    cursor: pointer;
    border-radius: 4px;
}
</style>