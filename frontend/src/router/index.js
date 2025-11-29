import AppLayout from '@/layout/AppLayout.vue';
import { createRouter, createWebHistory } from 'vue-router';

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: '/',
            component: AppLayout, // Ini adalah kerangka dengan Sidebar/Navbar Sakai
            children: [
                // --- KELOMPOK MONITORING UTAMA ---
                {
                    path: '/',
                    name: 'dashboard',
                    // Menggunakan Dashboard.vue bawaan Sakai untuk tampilan utama
                    component: () => import('@/views/Dashboard.vue') 
                },
                {
                    path: '/resources',
                    name: 'system-resources',
                    component: () => import('@/views/SystemResources.vue') // Halaman untuk Resources Detail
                },

                // --- KELOMPOK DETEKSI & PERTAHANAN ---
                {
                    path: '/attacks',
                    name: 'attack-logs',
                    component: () => import('@/views/AttackLogs.vue') // Halaman untuk Tabel Log Serangan
                },
                {
                    path: '/firewall',
                    name: 'block-management',
                    component: () => import('@/views/BlockManagement.vue') // Halaman untuk melihat/mengelola Address List
                },

                // --- KELOMPOK MANAJEMEN PERANGKAT ---
                {
                    path: '/routers',
                    name: 'router-list',
                    component: () => import('@/views/RouterList.vue') // Halaman untuk List & Hapus Router
                },

                // --- KELOMPOK NOTIFIKASI & SETTINGS ---
                {
                    path: '/notifications',
                    name: 'notification-status',
                    component: () => import('@/views/NotificationStatus.vue')
                },
                {
                    path: '/settings',
                    name: 'settings',
                    component: () => import('@/views/Settings.vue')
                },
                
                {
                    path: '/pages/crud',
                    name: 'crud',
                    component: () => import('@/views/pages/Crud.vue')
                },
                {
                    path: '/documentation',
                    name: 'documentation',
                    component: () => import('@/views/pages/Documentation.vue')
                }
            ]
        },

        // --- RUTE DI LUAR LAYOUT UTAMA (Error Pages) ---
        {
            path: '/pages/notfound',
            name: 'notfound',
            component: () => import('@/views/pages/NotFound.vue')
        },
        {
            path: '/auth/login',
            name: 'login',
            component: () => import('@/views/pages/auth/Login.vue')
        },

        {
            path: '/:catchAll(.*)',
            redirect: '/pages/notfound' 
        }
    ]
});

export default router;