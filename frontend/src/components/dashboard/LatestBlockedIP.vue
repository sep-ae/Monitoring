<template>
    <div class="card">
        <div class="font-semibold text-xl mb-4">IP Terblokir Terbaru</div>

        <DataTable
            :value="blocked"
            responsiveLayout="scroll"
        >
            <!-- IP Address -->
            <Column field="ip_address" header="IP Address" style="width: 25%"></Column>

            <!-- Alasan Blok -->
            <Column field="reason" header="Alasan" style="width: 30%"></Column>

            <!-- Router ID -->
            <Column field="router_id" header="Router" style="width: 15%"></Column>

            <!-- Timestamp -->
            <Column header="Waktu" style="width: 30%">
                <template #body="slotProps">
                    {{ formatDate(slotProps.data.timestamp) }}
                </template>
            </Column>
        </DataTable>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

const blocked = ref([]);

// Format waktu Indonesia
function formatDate(dateStr) {
    return new Date(dateStr).toLocaleString("id-ID", {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit"
    });
}

onMounted(async () => {
    const res = await fetch(API_ENDPOINTS.DASHBOARD_STATUS);
    const data = await res.json();

    blocked.value = data.latestBlockedIPs;
});
</script>
