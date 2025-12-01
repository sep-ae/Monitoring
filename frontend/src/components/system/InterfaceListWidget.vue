<template>
    <div class="card">
        <div class="font-semibold text-xl mb-4">
            Daftar Interface
            <span class="text-sm text-muted-color ml-2">(auto refresh 5 detik)</span>
        </div>

        <DataTable
            :value="interfaces"
            responsiveLayout="scroll"
            tableStyle="min-width: 100%"
        >

            <!-- NAMA -->
            <Column field="name" header="Nama" style="width: 15%">
                <template #body="slotProps">
                    <span class="font-medium">{{ slotProps.data.name }}</span>
                </template>
            </Column>

            <!-- TIPE -->
            <Column field="type" header="Tipe" style="width: 10%">
                <template #body="slotProps">
                    <span class="capitalize">{{ slotProps.data.type }}</span>
                </template>
            </Column>

            <!-- STATUS -->
            <Column header="Status" style="width: 10%">
                <template #body="slotProps">
                    <span 
                        :class="slotProps.data.running ? 'text-green-500' : 'text-red-500'"
                        class="font-medium"
                    >
                        {{ slotProps.data.running ? 'Running' : 'Stopped' }}
                    </span>
                </template>
            </Column>

            <!-- IP -->
            <Column field="ip" header="IP Address" style="width: 20%" />

            <!-- RX TOTAL -->
            <Column header="RX Total" style="width: 15%">
                <template #body="slotProps">
                    {{ formatBytes(slotProps.data.rx_total) }}
                </template>
            </Column>

            <!-- TX TOTAL -->
            <Column header="TX Total" style="width: 15%">
                <template #body="slotProps">
                    {{ formatBytes(slotProps.data.tx_total) }}
                </template>
            </Column>

            <!-- MAC -->
            <Column field="mac" header="MAC Address" style="width: 15%" />

        </DataTable>
    </div>
</template>


<script setup>
import { ref, watch, onMounted, onUnmounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

const props = defineProps({
    routerId: Number
});

const interfaces = ref([]);
let intervalId = null;

// Format bytes ke human readable
function formatBytes(bytes) {
    if (!bytes) return "0 B";
    const units = ["B", "KB", "MB", "GB", "TB"];
    let i = 0;
    while (bytes >= 1024 && i < units.length - 1) {
        bytes /= 1024;
        i++;
    }
    return bytes.toFixed(1) + " " + units[i];
}

// Load interface
async function loadInterfaces() {
    if (!props.routerId) return;

    const res = await fetch(API_ENDPOINTS.INTERFACE_LIST(props.routerId));
    interfaces.value = await res.json();
}

watch(() => props.routerId, loadInterfaces);

onMounted(() => {
    loadInterfaces();

    // AUTO REFRESH 5 DETIK
    intervalId = setInterval(loadInterfaces, 5000);
});

onUnmounted(() => {
    // Hapus interval saat komponen pindah halaman
    if (intervalId) clearInterval(intervalId);
});
</script>

<style scoped>
.card {
    padding: 1.5rem;
}
</style>
