import { createRouter, createWebHistory } from 'vue-router';
import Cookies from "js-cookie";

const routes = [
  { path: '/', redirect: '/dashboard' },
  { 
    path: '/signin', 
    component: () => import('@/views/User_signin.vue'), 
  },
  { 
    path: '/signup', 
    component: () => import('@/views/User_signup.vue'),
  },
  
  // User ทั่วไป
  { 
    path: '/dashboard', 
    component: () => import('@/views/Dashboard.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] } 
  },
  { 
    path: '/my_reservation', 
    component: () => import('@/views/My_reservation.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] }
  },

  { 
    path: '/test', 
    component: () => import('@/views/Test.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] }
  },

  // Admin/Teacher
  // 1. เส้นทางสำหรับ "สร้างห้องใหม่"
  { 
    path: '/create_room', 
    name: 'CreateRoom', // ตั้งชื่อเพื่อให้เรียกใช้ง่าย router.push({ name: 'CreateRoom' })
    component: () => import('@/views/Manage_room.vue'), // *** ไฟล์ Form ที่เราทำเมื่อกี้ ***
    meta: { roles: ['admin', 'user'] } 
  },
  // 2. เส้นทางสำหรับ "แก้ไขห้อง" (ต้องมี :id)
  { 
    path: '/edit_room/:id', 
    name: 'EditRoom',
    component: () => import('@/views/Manage_room.vue'), // *** ใช้ไฟล์เดิม ***
    meta: { roles: ['admin', 'user'] } 
  },
  { 
    path: '/approval_request', 
    component: () => import('@/views/Approval_request.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] } 
  },
  { 
    path: '/room_detail/:id', 
    name: 'room-detail', 
    component: () => import('@/views/Room_detail.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] }
  },
  { 
    path: '/verify', 
    name: 'verify', 
    component: () => import('@/views/Verify.vue'),
    meta: { roles: ['unverified'] }
  },
  { 
    path: '/calendar', 
    name: 'calendar', 
    component: () => import('@/views/Calendar.vue'),
    meta: { roles: ['admin', 'teacher', 'user'] }
  },
  {
    path: '/404',
    name: '404-direct',
    component: () => import('@/views/Not_found.vue')
  },
  {
    path: '/:pathMatch(.*)*', 
    name: 'not-found',
    component: () => import('@/views/Not_found.vue'),
  }
];

const router = createRouter({ 
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    return { top: 0 }
  }
});

router.beforeEach((to, from, next) => {
  const userRole = Cookies.get('userRole') || 'guest';

  // 1. ถ้าหน้านี้ต้องการ role 'admin' แต่คนเข้าไม่ใช่ admin
  if (to.meta.role === 'admin' && userRole !== 'admin') {
    alert('⛔ Access Denied: สำหรับ Admin เท่านั้น');
    next('/dashboard'); // เตะกลับหน้าหลัก
  }
  // 2. ถ้าหน้านี้ต้องการ role 'professor'
  else if (to.meta.role === 'professor' && userRole !== 'professor' && userRole !== 'admin') {
    alert('⛔ Access Denied: สำหรับ Professor เท่านั้น');
    next('/dashboard');
  }
  else if(to.meta.role === 'unverified' && userRole != 'unverified'){
    alert('You already verified!');
    next('/dashboard');
  }
  // 3. ถ้าเป็นหน้า User ทั่วไป แต่ยังไม่ได้ Login (เป็น guest)
  else if (to.meta.role === 'user' && userRole === 'guest') {
     // อนุญาตให้เข้าได้ หรือจะเตะไป Login ก็ได้แล้วแต่ Logic
     next(); 
  }
  else if (to.meta.requiresAuth && userRole === 'guest') {
    alert('Please sign in first!');
    next('/signin'); // เตะไปหน้าล็อกอิน
  }
  else {
    next(); // อนุญาตให้ผ่าน
  }
});

export default router;
