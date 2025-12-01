<template>
    <div class="card">
        <div class="font-semibold text-xl mb-4">Daftar Services</div>

        <DataTable
            :value="services"
            responsiveLayout="scroll"
            tableStyle="min-width: 100%"
        >

            <!-- SERVICE NAME -->
            <Column field="name" header="Service" style="width: 30%">
                <template #body="slotProps">
                    <span class="font-medium capitalize">{{ slotProps.data.name }}</span>
                </template>
            </Column>

            <!-- PORT -->
            <Column field="port" header="Port" style="width: 20%">
                <template #body="slotProps">
                    <span class="font-medium">{{ slotProps.data.port }}</span>
                </template>
            </Column>

            <!-- STATUS -->
            <Column header="Status" style="width: 20%">
                <template #body="slotProps">
                    <span 
                        :class="slotProps.data.disabled ? 'text-red-500' : 'text-green-500'"
                        class="font-semibold"
                    >
                        {{ slotProps.data.disabled ? 'Disabled' : 'Enabled' }}
                    </span>
                </template>
            </Column>

        </DataTable>
    </div>
</template>


<script setup>
import { ref, watch, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

const props = defineProps({
    routerId: Number
});

const services = ref([]);

async function loadServices() {
    if (!props.routerId) return;

    const res = await fetch(API_ENDPOINTS.SERVICES_LIST(props.routerId));
    services.value = await res.json();
}

watch(() => props.routerId, loadServices);
onMounted(loadServices);
</script>

<style scoped>
.card {
    padding: 1.5rem;
}
</style>
