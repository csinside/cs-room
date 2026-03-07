import axios from "axios";
import Cookies from "js-cookie";
import { useAuth } from "@/services/useAuth";

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const api = axios.create({
    baseURL: baseURL,
    timeout: 60000,
    withCredentials: true,
});

export const fetchCsrfToken = async () => {
    try {
        const response = await api.get('/api/csrf-token');
        const isHttps = window.location.protocol === 'https:';
        Cookies.set("csrf_token", response.data.csrf_token, { 
            secure: isHttps, 
            sameSite: 'strict' 
        });
    } catch (error) {
        console.error("Failed to fetch CSRF token:", error);
    }
};

api.interceptors.request.use(
    (config) => {
        //const token = localStorage.getItem("user_token");
        const token = Cookies.get("user_token");
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        
        const csrfToken = Cookies.get("csrf_token");
        if (csrfToken && ["post", "put", "delete", "patch"].includes(config.method?.toLowerCase())) {
            config.headers["X-CSRF-Token"] = csrfToken;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;
        const { useAuth } = await import('@/services/useAuth');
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

        if (error.response?.status === 403 && error.response?.data?.detail?.includes("CSRF")) {
            console.warn("CSRF token expired or invalid. Refetching...");
            
            // Re-fetch the token
            await fetchCsrfToken();
            
            // Alert the user to try their action again
            alert("Your security token expired. We have refreshed it. Please try submitting again.");
            
            // Optional: You could automatically retry the original request here
            // originalRequest.headers["X-CSRF-Token"] = csrfTokenStr;
            // return api(originalRequest);
        }

        return Promise.reject(error);
    }
);

export default api;
