import axios from "axios";
import Cookies from "js-cookie";
import { useAuth } from "@/services/useAuth";

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: baseURL,
    timeout: 60000,
});

api.interceptors.request.use(
    (config) => {
        //const token = localStorage.getItem("user_token");
        const token = Cookies.get("user_token");
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;
        const { logout } = useAuth(); // Destructure logout from the composable

        // If we get a 401 Unauthorized, it means the token is invalid/expired
        if (error.response?.status === 401 && !originalRequest._retry) {

            if (!window.isLoggingOut) {
                window.isLoggingOut = true;
                // OPTIONAL: Insert Token Refresh logic here (see previous response)
                // If refresh is not implemented or fails:

                // 1. Show the alert
                alert("Your session has expired. Please log in again.");

                // 2. Perform cleanup
                logout();

                // 3. Redirect
                if (window.location.pathname !== '/signin') {
                    window.isLoggingOut = false;
                    window.location.href = "/signin";
                }
            }
        }
        return Promise.reject(error);
    }
);

export default api;
