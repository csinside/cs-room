import { createApp } from 'vue'
import VCalendar from 'v-calendar';
import "./assets/css/navbar.css"
import 'v-calendar/style.css';
// import App from './App.vue'
import App from './Page_user.vue'
// import App from './Page_teacher.vue'
// import App from './Page_admin.vue'
import router from './router'


const app = createApp(App);
app.use(VCalendar, {})

app.use(router);
app.mount("#app")
