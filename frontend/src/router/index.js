import { createRouter, createWebHistory } from 'vue-router';
import User_login from '@/views/User_signin.vue';
import User_signup from '@/views/User_signup.vue';
import Dashboard from '@/views/Dashboard.vue';
import My_reservation from '@/views/My_reservation.vue';
import Manage_room from '@/views/Manage_room.vue';
import Approval_request from '@/views/Approval_request.vue';
import Room_detail from '@/views/Room_detail.vue';
import App from '@/App.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/signin', component: User_login },
  { path: '/signup', component: User_signup },
  { path: '/dashboard', component: Dashboard },
  { path: '/my_reservation', component: My_reservation},
  { path: '/manage_room', component: Manage_room },
  { path: '/approval_request', component: Approval_request },
  { path: '/room_detail', component: Room_detail },
  { path: '/application', component: App},
  { path: '/room_detail/:id', name: 'room-detail', component: Room_detail }
];

const router = createRouter({ 
  history: createWebHistory(),
  routes,
});

export default router;