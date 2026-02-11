import { createApp } from 'vue'
import VCalendar from 'v-calendar';

import 'v-calendar/style.css';
// import App from './Page_user.vue'
// import App from './Page_teacher.vue'
import App from './Page_admin.vue'
import router from './router'

import "./assets/css/navbar.css"

const app = createApp(App);
app.use(VCalendar, {})

app.use(router);
app.mount("#app")
