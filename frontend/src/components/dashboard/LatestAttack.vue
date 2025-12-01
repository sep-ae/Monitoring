<template>
    <div class="card">
        <div class="font-semibold text-xl mb-4">Serangan Terbaru</div>

        <DataTable
            :value="attacks"
            responsiveLayout="scroll"
        >
            <!-- Kolom IP -->
            <Column field="src_ip" header="Sumber IP" style="width: 25%"></Column>

            <!-- Kolom Jenis Serangan -->
            <Column field="attack_type" header="Tipe Serangan" style="width: 20%">
                <template #body="slotProps">
                    <span class="font-medium capitalize">
                        {{ slotProps.data.attack_type }}
                    </span>
                </template>
            </Column>

            <!-- Kolom Detail -->
            <Column field="detail" header="Detail" style="width: 30%"></Column>

            <!-- Kolom Waktu -->
            <Column header="Waktu" style="width: 25%">
                <template #body="slotProps">
                    {{ formatDate(slotProps.data.timestamp) }}
                </template>
            </Column>
        </DataTable>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { API_ENDPOINTS } from '@/config/api';

const attacks = ref([]);

// Format waktu jadi lebih rapi (opsional)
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

    attacks.value = data.latestAttacks;
});
</script>
