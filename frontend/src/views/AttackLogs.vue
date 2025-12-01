<script setup>
import { ref, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

// PrimeVue
import DataTable from "primevue/datatable";
import Column from "primevue/column";
import Button from "primevue/button";

const attacks = ref([]);
const loading = ref(true);

function formatDate(dateStr) {
    return new Date(dateStr).toLocaleString("id-ID", {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit"
    });
}

async function loadAttacks() {
    loading.value = true;

    const res = await fetch(API_ENDPOINTS.ALL_ATTACKS);
    attacks.value = await res.json();

    loading.value = false;
}

onMounted(loadAttacks);
</script>

<template>
    <div class="card">

        <!-- HEADER -->
        <div class="flex justify-between items-center mb-6">
            <h1 class="text-2xl font-bold text-gray-900 dark:text-gray-200">
                Log Serangan
            </h1>

            <Button 
                label="Refresh"
                icon="pi pi-refresh"
                class="p-button-info p-button-rounded shadow-2"
                @click="loadAttacks"
            />
        </div>

        <!-- TABEL ATTACK LOG -->
        <DataTable
            :value="attacks"
            class="text-base"
            responsiveLayout="scroll"
            dataKey="id"
            :paginator="true"
            :rows="12"
            :loading="loading"
            :rowClass="() => 'custom-row'"
        >
            <!-- Router Name -->
            <Column field="router_name" header="Router" headerClass="table-header">
                <template #body="{data}">
                    <span class="font-semibold text-gray-700 dark:text-gray-200 hover:underline cursor-pointer">
                        {{ data.router_name }}
                    </span>
                </template>
            </Column>

            <!-- Sumber IP -->
            <Column field="src_ip" header="IP Penyerang" headerClass="table-header">
                <template #body="{data}">
                    <span class="text-gray-700 dark:text-gray-200">{{ data.src_ip }}</span>
                </template>
            </Column>

            <!-- Tipe -->
            <Column field="attack_type" header="Tipe" headerClass="table-header">
                <template #body="{data}">
                    <span
                        class="px-3 py-1 rounded-full text-sm font-bold capitalize"
                        :class="{
                            'bg-red-500 text-white': data.attack_type === 'ddos',
                            'bg-orange-500 text-white': data.attack_type === 'bruteforce',
                            'bg-yellow-500 text-white': data.attack_type === 'scan',
                            'bg-blue-500 text-white': data.attack_type === 'port'
                        }"
                    >
                        {{ data.attack_type }}
                    </span>
                </template>
            </Column>

            <!-- Detail -->
            <Column field="detail" header="Detail" headerClass="table-header">
                <template #body="{data}">
                    <span class="text-gray-600 dark:text-gray-300 text-sm">
                        {{ data.detail }}
                    </span>
                </template>
            </Column>

            <!-- Waktu -->
            <Column header="Waktu" headerClass="table-header">
                <template #body="{data}">
                    <span class="text-gray-700 dark:text-gray-200">
                        {{ formatDate(data.timestamp) }}
                    </span>
                </template>
            </Column>

            <!-- Status -->
            <Column header="Status" headerClass="table-header" bodyClass="text-center">
                <template #body="{data}">
                    <span
                        :class="[
                            'px-3 py-1 rounded-full text-sm font-semibold',
                            data.blocked ? 'bg-green-500 text-white' : 'bg-gray-500 text-white'
                        ]"
                    >
                        {{ data.blocked ? 'Diblokir' : 'Tidak' }}
                    </span>
                </template>
            </Column>

            <!-- EMPTY STATE -->
            <template #empty>
                <div class="text-center py-5 text-gray-500">
                    Belum ada log serangan.
                </div>
            </template>

        </DataTable>
    </div>
</template>

<style scoped>
.table-header {
    font-weight: 700;
    font-size: 15px;
    text-align: center;
    color: #374151 !important; /* gray-700 */
}

.custom-row {
    height: 58px;
}
</style>
