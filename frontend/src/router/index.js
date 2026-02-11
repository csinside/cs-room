import { createRouter, createWebHistory } from 'vue-router';
import UserLogin from '../views/UserLogin.vue';
import UserRegister from '../views/UserRegister.vue';
import HomeViews from '../views/HomeViews.vue';
import Dashboard from '@/views/Dashboard.vue';
import My_reservation from '@/views/My_reservation.vue';
import Manage_room from '@/views/Manage_room.vue';
import Approval_request from '@/views/Approval_request.vue';
import Room_detail from '@/views/Room_detail.vue';

const routes = [ 
  { path: '/', redirect: '/login' },
  { path: '/login', component: UserLogin },
  { path: '/register', component: UserRegister },
  { path: '/home', component: HomeViews },
  { path: '/dashboard', component: Dashboard },
  { path: '/my_reservation', component: My_reservation},
  { path: '/manage_room', component: Manage_room },
  { path: '/approval_request', component: Approval_request },
  { path: '/room_detail', component: Room_detail }
];

const router = createRouter({ 
  history: createWebHistory(),
  routes,
});

export default router;