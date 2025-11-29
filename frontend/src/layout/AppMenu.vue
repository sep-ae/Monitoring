<script setup>
import { ref } from 'vue';

import AppMenuItem from './AppMenuItem.vue'; 

const model = ref([
    {
        label: 'MONITORING UTAMA',
        items: [
            { 
                label: 'Dashboard Monitoring', 
                icon: 'pi pi-fw pi-desktop', 
                to: '/' 
            },
            { 
                label: 'System Resources', 
                icon: 'pi pi-fw pi-chart-bar', 
                to: '/resources' 
            }
        ]
    },
    {
        label: 'DETEKSI & PERTAHANAN',
        items: [
            { 
                label: 'Attack Logs (IDS/IPS)', 
                icon: 'pi pi-fw pi-exclamation-triangle', 
                to: '/attacks' 
            },
            { 
                label: 'Block Management', 
                icon: 'pi pi-fw pi-lock', 
                to: '/firewall'
            }
        ]
    },
    {
        label: 'MANAJEMEN PERANGKAT',
        items: [
            { 
                label: 'Router List (Multi-Target)', 
                icon: 'pi pi-fw pi-server', 
                to: '/routers' 
            }
        ]
    },
    {
        label: 'NOTIFIKASI & LOG',
        items: [
            { 
                label: 'Telegram Notif Status', 
                icon: 'pi pi-fw pi-bell', 
                to: '/notifications' 
            },
            { 
                label: 'Settings', 
                icon: 'pi pi-fw pi-cog', 
                to: '/settings' 
            }
        ]
    }
]);
</script>

<template>
    <ul class="layout-menu">
        <template v-for="(item, i) in model" :key="item">
            <app-menu-item v-if="!item.separator" :item="item" :index="i"></app-menu-item>
            <li v-if="item.separator" class="menu-separator"></li>
        </template>
    </ul>
</template>

<style lang="scss" scoped></style>
