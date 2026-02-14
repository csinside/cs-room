<template>
  <div class="w-full h-screen">
    <Iridescence 
      :color="[0, 0.6, 0.8]"
      :speed="0.5"
      :amplitude="0.1"
      :mouseReact="true"
    />
  </div>
</template>

<script setup lang="ts">
  import Iridescence from "./components/Iridescence.vue";
</script>