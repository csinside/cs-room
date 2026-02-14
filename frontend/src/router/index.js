import { createRouter, createWebHistory } from 'vue-router';
// Import views... (เหมือนเดิม)

const routes = [
  { path: '/', redirect: '/dashboard' },
  { 
    path: '/signin', 
    component: () => import('@/views/User_signin.vue'), 
    // meta: { hideNavbar: true } // หน้า login ไม่ควรมี navbar
  },
  { 
    path: '/signup', 
    component: () => import('@/views/User_signup.vue'),
    // meta: { hideNavbar: true }
  },
  
  // กลุ่มหน้าของ User ทั่วไป
  { 
    path: '/dashboard', 
    component: () => import('@/views/Dashboard.vue'),
    meta: { role: 'user' } 
  },
  { 
    path: '/my_reservation', 
    component: () => import('@/views/My_reservation.vue'),
    meta: { role: 'user' }
  },

  // กลุ่มหน้าของ Admin/Teacher
  { 
    path: '/manage_room', 
    component: () => import('@/views/Manage_room.vue'),
    meta: { role: 'admin' } 
  },
  { 
    path: '/approval_request', 
    component: () => import('@/views/Approval_request.vue'),
    meta: { role: 'teacher' } 
  },
  
  // หน้าที่มี Parameter
  { 
    path: '/room_detail/:id', 
    name: 'room-detail', 
    component: () => import('@/views/Room_detail.vue'),
    meta: { role: 'user' }
  },
  { 
    path: '/edit_room/:id', 
    name: 'edit-room', 
    component: () => import('@/views/Edit_room.vue'),
    meta: { role: 'admin' }
  }
];

const router = createRouter({ 
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const userRole = localStorage.getItem('userRole') || 'guest';

  // 1. ถ้าหน้านี้ต้องการ role 'admin' แต่คนเข้าไม่ใช่ admin
  if (to.meta.role === 'admin' && userRole !== 'admin') {
    alert('⛔ Access Denied: สำหรับ Admin เท่านั้น');
    next('/dashboard'); // เตะกลับหน้าหลัก
  }
  // 2. ถ้าหน้านี้ต้องการ role 'teacher'
  else if (to.meta.role === 'teacher' && userRole !== 'teacher' && userRole !== 'admin') {
    alert('⛔ Access Denied: สำหรับ Teacher เท่านั้น');
    next('/dashboard');
  }
  // 3. ถ้าเป็นหน้า User ทั่วไป แต่ยังไม่ได้ Login (เป็น guest)
  else if (to.meta.role === 'user' && userRole === 'guest') {
     // อนุญาตให้เข้าได้ หรือจะเตะไป Login ก็ได้แล้วแต่ Logic
     next(); 
  }
  else {
    next(); // อนุญาตให้ผ่าน
  }
});

export default router;