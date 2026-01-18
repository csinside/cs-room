<template>
  <section>
    <h1>This is users list</h1>

    <ul>
      <li v-for="user in users" :key="user.username">
        {{ user.username }}
      </li>
    </ul>
</section>
</template>

<script>
import axios from 'axios'

export default {
  data() {
    return {
      users: []
    }
  },

  async mounted() {
    const res = await axios.get("http://localhost:8000/users/")
    this.users = res.data
  }
}
</script>

