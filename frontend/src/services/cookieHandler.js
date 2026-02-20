import { ref } from 'vue';

export function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) {
    return parts.pop().split(";").shift();
  }
  return null;
}

export function setCookie(name, value, days = 7) {
  const maxAge = 60 * 60 * 24 * days;

  document.cookie = `${name}=${value};
    max-age=${maxAge};
    path=/;
    Secure;
    SameSite=Strict`;
}

export function deleteCookie(name) {
  document.cookie = `${name}=; Max-Age=0; path=/;`;
}

// โหลดค่าจาก cookie ตอนเริ่มต้น
const currentRole = ref(getCookie('userRole') || 'guest');

export function useAuth() {

  const setRole = (role) => {
    currentRole.value = role;

    if (role) {
      setCookie('userRole', role);
    } else {
      deleteCookie('userRole');
    }
  };

  return {
    currentRole,
    setRole
  };
}
