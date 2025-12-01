<script setup>
import LatestAttack from '@/components/dashboard/LatestAttack.vue';
import LatestBlockedIP from '@/components/dashboard/LatestBlockedIP.vue';
import StatsWidget from '@/components/dashboard/StatsWidget.vue';
</script>

<template>
    <div class="grid grid-cols-12 gap-8">
        <StatsWidget />

        <div class="col-span-12 xl:col-span-6">
            <LatestAttack />
        </div>

        <div class="col-span-12 xl:col-span-6">
            <LatestBlockedIP />
        </div>
    </div>
</template>
