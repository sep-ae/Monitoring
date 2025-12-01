<script setup>
import { ref, watch, onMounted, onUnmounted } from "vue";
import { API_ENDPOINTS } from "@/config/api";

const props = defineProps({
    routerId: Number
});

const health = ref({});
const memoryUsed = ref(0);
const hddUsed = ref(0);
let interval = null;

function formatBytes(bytes) {
    if (!bytes) return "-";

    const units = ["B", "KB", "MB", "GB", "TB"];
    let i = 0;

    while (bytes >= 1024 && i < units.length - 1) {
        bytes /= 1024;
        i++;
    }
    return bytes.toFixed(1) + " " + units[i];
}

async function loadHealth() {
    if (!props.routerId) return;

    const res = await fetch(API_ENDPOINTS.SYSTEM_RESOURCE(props.routerId));
    const data = await res.json();
    health.value = data;

    if (data.total_memory > 0) {
        const used = data.total_memory - data.free_memory;
        memoryUsed.value = Math.floor((used / data.total_memory) * 100);
    }

    if (data.total_hdd > 0) {
        const usedHDD = data.total_hdd - data.free_hdd;
        hddUsed.value = Math.floor((usedHDD / data.total_hdd) * 100);
    }
}

watch(() => props.routerId, () => {
    loadHealth(); // load awal
});

onMounted(() => {
    loadHealth();

    interval = setInterval(() => {
        loadHealth();
    }, 5000); // refresh 5 detik
});

onUnmounted(() => {
    clearInterval(interval);
});
</script>

<template>
    <div class="grid grid-cols-12 gap-8">

        <!-- CPU STATUS -->
        <div class="col-span-12 lg:col-span-6 xl:col-span-3">
            <div class="card mb-0">
                <div class="flex justify-between mb-4">
                    <div>
                        <span class="block text-muted-color font-medium mb-4">CPU Status</span>
                        <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">
                            {{ health.cpu_load }}%
                        </div>
                    </div>
                    <div class="flex items-center justify-center bg-red-100 dark:bg-red-400/10 rounded-border"
                        style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-chart-line text-red-500 !text-xl"></i>
                    </div>
                </div>

                <span class="text-primary font-medium">
                    {{ health.cpu_count }} Core • {{ health.architecture }}
                </span>
            </div>
        </div>

        <!-- MEMORY -->
        <div class="col-span-12 lg:col-span-6 xl:col-span-3">
            <div class="card mb-0">
                <div class="flex justify-between mb-4">
                    <div>
                        <span class="block text-muted-color font-medium mb-4">Memory Usage</span>
                        <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">
                            {{ memoryUsed }}%
                        </div>
                    </div>
                    <div class="flex items-center justify-center bg-cyan-100 dark:bg-cyan-400/10 rounded-border"
                        style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-database text-cyan-500 !text-xl"></i>
                    </div>
                </div>

                <span class="text-primary font-medium">
                    {{ formatBytes(health.total_memory - health.free_memory) }}
                    / 
                    {{ formatBytes(health.total_memory) }}
                </span>
            </div>
        </div>

        <!-- STORAGE -->
        <div class="col-span-12 lg:col-span-6 xl:col-span-3">
            <div class="card mb-0">
                <div class="flex justify-between mb-4">
                    <div>
                        <span class="block text-muted-color font-medium mb-4">Storage Usage</span>
                        <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">
                            {{ hddUsed }}%
                        </div>
                    </div>
                    <div class="flex items-center justify-center bg-yellow-100 dark:bg-yellow-400/10 rounded-border"
                        style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-folder text-yellow-500 !text-xl"></i>
                    </div>
                </div>

                <span class="text-primary font-medium">
                    {{ formatBytes(health.total_hdd - health.free_hdd) }}
                    /
                    {{ formatBytes(health.total_hdd) }}
                </span>
            </div>
        </div>

        <!-- SYSTEM INFO -->
        <div class="col-span-12 lg:col-span-6 xl:col-span-3">
            <div class="card mb-0">
                <div class="flex justify-between mb-4">
                    <div>
                        <span class="block text-muted-color font-medium mb-4">System Info</span>
                        <div class="text-surface-900 dark:text-surface-0 font-medium text-xl">
                            {{ health.board_name }}
                        </div>
                    </div>
                    <div class="flex items-center justify-center bg-indigo-100 dark:bg-indigo-400/10 rounded-border"
                        style="width: 2.5rem; height: 2.5rem">
                        <i class="pi pi-cog text-indigo-500 !text-xl"></i>
                    </div>
                </div>

                <span class="text-primary font-medium">
                    {{ health.version }} • {{ health.uptime }}
                </span>
            </div>
        </div>

    </div>
</template>
