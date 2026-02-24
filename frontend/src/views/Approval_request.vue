<template>
	<div class="page-container">
		<div class="status-summary-cards">
			<div class="card-wrapper card-item">
				<img src="../assets/total_reservation.png" alt="icon" class="size-cards" />
				<div class="card-text">
				<h2 class="number-total-reservation">{{ stats.total }}</h2>
				</div>
			</div>
			<div class="card-wrapper card-item">
				<img src="../assets/pending.png" alt="icon" class="size-cards" />
				<div class="card-text">
				<h2 class="number-pending">{{ stats.pending }}</h2>
				</div>
			</div>
			<div class="card-wrapper card-item">
				<img src="../assets/approved.png" alt="icon" class="size-cards" />
				<div class="card-text">
				<h2 class="number-approved">{{ stats.approved }}</h2>
				</div>
			</div>
			<div class="card-wrapper card-item">
				<img src="../assets/rejected.png" alt="icon" class="size-cards" />
				<div class="card-text">
				<h2 class="number-rejected">{{ stats.rejected }}</h2>
			</div>
			</div>
		</div>
  </div>
</template>

<script setup>
  import { ref, onMounted } from 'vue';
  import api from "@/services/api";
	const stats = ref({
		total: 20,
		pending: 21,
		approved: 22,
		rejected: 23
	});
  const requests = ({});

  const fetchRequests = async () => {
    if(localStorage.getItem("userRole") === "admin"){
      try {
        const response = await api.get("/admin/request_list");
        requests.value = response.data; 
      } catch (error) {
        console.error("Failed to load reservations:", error);
      }
    }
    if(localStorage.getItem("userRole") === "teacher"){
      try {
        const response = await api.get("/professor/request_list");
        requests.value = response.data; 
      } catch (error) {
        console.error("Failed to load reservations:", error);
      }
    }
  };

  onMounted(() => {
    fetchRequests();
  });

</script>

<style scoped>
* {
  box-sizing: border-box;
}

.page-container {
  position: relative;
  width: 100%;
  min-height: 100vh;
  background-color: #f5f5f5;
  padding-top: 120px;
  padding-left: 110px;
  padding-right: 110px;
}

.status-summary-cards {
  width: 100%; 
  max-width: 1069px; 
  display: flex;        
  flex-wrap: wrap;      
  justify-content: center; 
  align-items: center;    
  gap: 20px;             
  margin: 0 auto;
	overflow: visible;      
  padding-top: 20px;
}

.size-cards {
  
  width: 100%;
  max-width: 250px;      
  height: auto;          
  object-fit: contain;
}

.card-wrapper {
  position: relative; 
  display: inline-block;
  overflow: visible; 
}

.card-text {
  position: absolute; 
  top: 65px;         
  left: 37px;         
  color: #ffffff;     
  pointer-events: none; 
}

.number-total-reservation {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #0F2E72; 
}

.number-pending {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #672500; 
}

.number-approved {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #003F2D; 
}

.number-rejected {
  margin: 5px 0 0 0;
  font-size: 35px;
  font-weight: 900;
	color: #77002A; 
}

.card-item {
  cursor: pointer;
  transition: transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.card-item:hover {
  transform: translateY(-10px) scale(1.05);
  z-index: 50;
}

</style>
