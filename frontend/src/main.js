import { createApp } from 'vue'
import VCalendar from 'v-calendar';
import "./css/navbar.css"
import 'v-calendar/style.css';
import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap/dist/js/bootstrap.bundle.min.js"; 

// import App from './components/Nav_user.vue'
// import App from './components/Nav_teacher.vue'
// import App from './components/Nav_admin.vue'
import router from './router'


const app = createApp(App);
app.use(VCalendar, {})

app.use(router);
app.mount("#app")
