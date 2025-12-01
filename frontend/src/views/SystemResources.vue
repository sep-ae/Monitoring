<script setup>
import { ref } from "vue";
import RouterSelector from "@/components/system/RouterSelector.vue";
import SystemStatsWidget from "@/components/system/SystemStatsWidget.vue";
import InterfaceListWidget from "@/components/system/InterfaceListWidget.vue";
import ServiceListWidget from "@/components/system/ServiceListWidget.vue"; 

const selectedRouterId = ref(null);

function handleRouterChange(id) {
    selectedRouterId.value = id;
}
</script>


<template>
    <div class="grid grid-cols-12 gap-8">
        
        <!-- ROUTER SELECTOR -->
        <div class="col-span-12">
            <RouterSelector @change="handleRouterChange" />
        </div>

        <!-- SYSTEM STATS -->
        <div class="col-span-12" v-if="selectedRouterId">
            <SystemStatsWidget :routerId="selectedRouterId" />
        </div>

        <div class="col-span-12" v-else>
            <div class="card p-4 text-center text-muted-color">
                Silakan pilih router terlebih dahulu.
            </div>
        </div>

        <!-- INTERFACE LIST (LEBIH LEBAR) -->
        <div 
            v-if="selectedRouterId"
            class="col-span-12 md:col-span-8 lg:col-span-8"
        >
            <InterfaceListWidget :routerId="selectedRouterId" />
        </div>

        <!-- SERVICE LIST (LEBIH KECIL) -->
        <div 
            v-if="selectedRouterId"
            class="col-span-12 md:col-span-4 lg:col-span-4"
        >
            <ServiceListWidget :routerId="selectedRouterId" />
        </div>


    </div>
</template>
