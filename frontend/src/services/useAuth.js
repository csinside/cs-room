// src/composables/useAuth.js
import { ref } from 'vue';

// สร้างตัวแปร Global State (อยู่นอก function เพื่อให้ค่าคงที่แม้เปลี่ยนหน้า)
const currentRole = ref(localStorage.getItem('userRole') || 'guest');

export function useAuth() {
  const setRole = (role) => {
    currentRole.value = role;
    if (role) {
      localStorage.setItem('userRole', role);
    } else {
      localStorage.removeItem('userRole');
    }
  };

  return {
    currentRole,
    setRole
  };
}