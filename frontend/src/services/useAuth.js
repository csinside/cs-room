//// src/composables/useAuth.js
//import { ref } from 'vue';
//import api from "@/services/api";
//
//// สร้างตัวแปร Global State (อยู่นอก function เพื่อให้ค่าคงที่แม้เปลี่ยนหน้า)
//
//const currentRole = ref(localStorage.getItem('userRole') || 'guest');
//
//export function useAuth() {
//  const setRole = async(role) => {
//
//    const response = await api.post("/profile")
//
//    currentRole.value = role;
//    if (role) {
//      localStorage.setItem('userRole', role);
//    } else {
//      localStorage.removeItem('userRole');
//    }
//  };
//
//  return {
//    currentRole,
//    setRole
//  };
//}

import { ref } from 'vue';
import api from "@/services/api";

const currentRole = ref(localStorage.getItem('userRole') || 'guest');
const currentUser = ref(null); // Store the full user object (email, role, etc.)

export function useAuth() {

  const fetchProfile = async () => {
    try {
      // Check if token exists before calling API
      if (!localStorage.getItem('user_token')) return;

      const response = await api.get("/users/profile"); // Match the backend GET
      currentUser.value = response.data.username;
      currentRole.value = response.data.role;

      localStorage.setItem('userRole', response.data.role);
      localStorage.setItem('userName', response.data.username);
    } catch (error) {
      console.error("Failed to fetch profile:", error);
      //logout();
    }
  };

  const logout = () => {
    localStorage.removeItem('user_token');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userName');
    currentUser.value = null;
    currentRole.value = 'guest';
  };

  // For Debug Tool: Manual override
  const setRole = (role) => {
    currentRole.value = role;
    if (role) {
      localStorage.setItem('userRole', role);
    } else {
      logout();
    }
  };

  return {
    currentRole,
    currentUser,
    fetchProfile,
    setRole,
    logout
  };
}
