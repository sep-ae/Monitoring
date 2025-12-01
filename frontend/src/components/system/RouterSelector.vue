<script setup>
import { ref, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";
import Dropdown from "primevue/dropdown";

const routers = ref([]);
const selectedRouter = ref(null);

const emit = defineEmits(["change"]);

onMounted(async () => {
    const res = await fetch(API_ENDPOINTS.ROUTERS);
    routers.value = await res.json();
});

// ketika router dipilih → kirim ID ke parent
function onChange() {
    emit("change", selectedRouter.value);
}
</script>

<template>
    <div class="card mb-4 p-4">
        <div class="font-semibold mb-2">Pilih Perangkat</div>

        <Dropdown
            v-model="selectedRouter"
            :options="routers"
            optionLabel="name"
            optionValue="id"
            placeholder="Pilih router..."
            class="w-full"
            @change="onChange"
        />
    </div>
</template>
