import { ref } from 'vue';
import api from "@/services/api";
import Cookies from "js-cookie";

//const currentRole = ref(localStorage.getItem('userRole') || 'guest');
//const currentUser = ref(null); // Store the full user object (email, role, etc.)

const currentRole = ref(Cookies.get('userRole') || 'guest');
const currentUser = ref(Cookies.get('userName') || null);

export function useAuth() {

  const fetchProfile = async () => {
    try {
      // Check if token exists before calling API
      //if (!localStorage.getItem('user_token')) return;
      if (!Cookies.get('user_token')) return;

      const response = await api.get("/users/profile"); // Match the backend GET
      currentUser.value = response.data.username;
      currentRole.value = response.data.role;

      //localStorage.setItem('userRole', response.data.role);
      //localStorage.setItem('userName', response.data.username);
      Cookies.set('user_token', Cookies.get('user_token'), { expires: 7, secure: true, sameSite: 'strict' });
      Cookies.set('userRole', response.data.role, { expires: 7, secure: true, sameSite: 'strict' });
      Cookies.set('userName', response.data.username, { expires: 7, secure: true, sameSite: 'strict' });
    } catch (error) {
      console.error("Failed to fetch profile:", error);
      //logout();
    }
  };

  const logout = () => {
    //localStorage.removeItem('user_token');
    //localStorage.removeItem('userRole');
    //localStorage.removeItem('userName');

    Cookies.remove('user_token');
    Cookies.remove('userRole');
    Cookies.remove('userName');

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
