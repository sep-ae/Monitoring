<script setup>
import { ref, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

// PrimeVue
import DataTable from "primevue/datatable";
import Column from "primevue/column";
import Button from "primevue/button";

// DATA STATE
const blockedList = ref([]);
const loading = ref(true);

// FORMAT DATE
function formatDate(dateStr) {
    return new Date(dateStr).toLocaleString("id-ID", {
        year: "numeric",
        month: "long",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit"
    });
}

// LOAD DATA
async function loadBlocked() {
    loading.value = true;

    const res = await fetch(API_ENDPOINTS.ALL_BLOCKED);
    blockedList.value = await res.json();

    loading.value = false;
}

// INIT
onMounted(loadBlocked);
</script>

<template>
    <div class="card p-6 shadow-lg rounded-xl">

        <!-- HEADER -->
        <div class="flex justify-between items-center mb-6">
            <h1 class="text-3xl font-extrabold text-gray-900 dark:text-gray-100 tracking-wide">
                Daftar IP Terblokir
            </h1>

            <Button 
                label="Refresh"
                icon="pi pi-refresh"
                class="p-button-info p-button-rounded px-4 py-2 text-sm shadow"
                @click="loadBlocked"
            />
        </div>

        <!-- TABLE -->
        <DataTable
            :value="blockedList"
            class="text-base"
            dataKey="id"
            responsiveLayout="scroll"
            :paginator="true"
            :rows="12"
            :loading="loading"
            :rowClass="() => 'custom-row'"
        >

            <!-- ROUTER NAME -->
            <Column 
                field="router_name" 
                header="Router" 
                headerClass="table-header text-center"
                bodyClass="text-center"
            >
                <template #body="{data}">
                    <span class="font-semibold text-blue-600 hover:underline cursor-pointer">
                        {{ data.router_name }}
                    </span>
                </template>
            </Column>

            <!-- IP ADDRESS -->
            <Column 
                field="ip_address" 
                header="IP Address" 
                headerClass="table-header text-center"
                bodyClass="text-center"
            >
                <template #body="{data}">
                    <span class="font-mono text-gray-900 dark:text-gray-200">
                        {{ data.ip_address }}
                    </span>
                </template>
            </Column>

            <!-- REASON -->
            <Column 
                field="reason" 
                header="Alasan Blokir" 
                headerClass="table-header text-center"
                bodyClass="text-center"
            >
                <template #body="{data}">
                    <span class="text-gray-800 dark:text-gray-200 font-medium">
                        {{ data.reason }}
                    </span>
                </template>
            </Column>

            <!-- TIMESTAMP -->
            <Column 
                header="Waktu" 
                headerClass="table-header text-center"
                bodyClass="text-center"
            >
                <template #body="{data}">
                    <span class="text-gray-800 dark:text-gray-100 font-medium">
                        {{ formatDate(data.timestamp) }}
                    </span>
                </template>
            </Column>

            <!-- ACTION BUTTON (DUMMY) -->
            <Column 
                header="Aksi" 
                headerClass="table-header text-center"
                bodyClass="text-center"
            >
                <template #body="{data}">
                    <Button 
                        label="Unblock"
                        icon="pi pi-trash"
                        class="p-button-rounded p-button-danger p-button-sm text-xs px-3"
                        @click="console.log('Dummy unblock:', data.id)"
                    />
                </template>
            </Column>

            <!-- EMPTY -->
            <template #empty>
                <div class="text-center py-5 text-gray-500 text-lg">
                    Tidak ada data blokiran.
                </div>
            </template>

        </DataTable>

    </div>
</template>

<style scoped>
.table-header {
    font-weight: 700;
    font-size: 16px;
    text-align: center !important;
    color: #1f2937 !important; /* gray-800 */
}

.custom-row {
    height: 60px;
    transition: background 0.2s ease;
}

.custom-row:hover {
    background: rgba(0, 0, 0, 0.05);
}
</style>
