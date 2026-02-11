import { createRouter, createWebHistory } from 'vue-router';
import UserLogin from '../views/UserLogin_2.vue';
import UserRegister from '../views/UserRegister.vue';
import HomeViews from '../views/HomeViews.vue';

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: UserLogin },
  { path: '/register', component: UserRegister },
  { path: '/home', component: HomeViews }
];

const router = createRouter({ 
  history: createWebHistory(),
  routes,
});

export default router;