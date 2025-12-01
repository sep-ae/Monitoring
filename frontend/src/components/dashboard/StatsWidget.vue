<template>
    <!-- TOTAL ROUTERS -->
    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-medium mb-4">Total Router</span>
                    <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">{{ totalRouters }}</div>
                </div>
                <div class="flex items-center justify-center bg-blue-100 dark:bg-blue-400/10 rounded-border"
                    style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-server text-blue-500 !text-xl"></i>
                </div>
            </div>
            <span class="text-primary font-medium">{{ totalRouters }} </span>
            <span class="text-muted-color"> Router terdaftar</span>
        </div>
    </div>

    <!-- ROUTERS ONLINE -->
    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-medium mb-4">Router Online</span>
                    <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">{{ onlineRouters }}</div>
                </div>
                <div class="flex items-center justify-center bg-green-100 dark:bg-green-400/10 rounded-border"
                    style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-wifi text-green-500 !text-xl"></i>
                </div>
            </div>
            <span class="text-primary font-medium">{{ onlineRouters }} </span>
            <span class="text-muted-color"> Router aktif</span>
        </div>
    </div>

    <!-- WA GATEWAY -->
    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-medium mb-4">WhatsApp Gateway</span>
                    <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">{{ waGatewayStatus }}</div>
                </div>
                <div class="flex items-center justify-center bg-orange-100 dark:bg-orange-400/10 rounded-border"
                    style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-whatsapp text-green-500 !text-xl"></i>
                </div>
            </div>
            <span class="text-primary font-medium">{{ waGatewayStatus }} </span>
            <span class="text-muted-color"> Status layanan</span>
        </div>
    </div>

    <!-- NOTIFICATION LOGS -->
    <div class="col-span-12 lg:col-span-6 xl:col-span-3">
        <div class="card mb-0">
            <div class="flex justify-between mb-4">
                <div>
                    <span class="block text-muted-color font-medium mb-4">Log Notifikasi</span>
                    <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">{{ notificationLogCount }}</div>
                </div>
                <div class="flex items-center justify-center bg-purple-100 dark:bg-purple-400/10 rounded-border"
                    style="width: 2.5rem; height: 2.5rem">
                    <i class="pi pi-bell text-purple-500 !text-xl"></i>
                </div>
            </div>
            <span class="text-primary font-medium">{{ notificationLogCount }}</span>
            <span class="text-muted-color"> Riwayat notifikasi</span>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

const totalRouters = ref(0);
const onlineRouters = ref(0);
const waGatewayStatus = ref("...");
const notificationLogCount = ref(0);

const loading = ref(true);

async function loadDashboard() {
    loading.value = true;

    const res = await fetch(API_ENDPOINTS.DASHBOARD_STATUS);
    const data = await res.json();

    totalRouters.value = data.summary.totalRouters;
    onlineRouters.value = data.summary.onlineRouters;
    waGatewayStatus.value = data.summary.waGatewayStatus;
    notificationLogCount.value = data.summary.notificationLogCount;

    loading.value = false;
}

onMounted(() => {
    loadDashboard();
});
</script>
