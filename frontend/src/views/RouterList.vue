<template>
    <div class="card">

        <!-- Header -->
        <div class="flex justify-between items-center mb-5">
            <h1 class="text-sm font-bold text-gray-200">
                Daftar Router
            </h1>

            <Button 
                label="Tambah Router"
                icon="pi pi-plus"
                class="p-button-success p-button-rounded shadow-2"
                @click="openNewRouterModal"
            />
        </div>

        <!-- Tabel Router -->
        <DataTable 
            :value="routers"
            class="text-sm"
            responsiveLayout="scroll"
            dataKey="id"
            :paginator="true"
            :rows="10"
            :rowClass="() => 'custom-row'"
            :loading="loading"
        >

            <!-- Nama Router -->
            <Column field="name" header="Nama Router" headerClass="table-header" />

            <!-- IP -->
            <Column field="host" header="IP Address" headerClass="table-header" />

            <!-- Port -->
            <Column field="port" header="Port" headerClass="table-header" />

            <!-- NOMOR WHATSAPP ADMIN (BARU) -->
            <Column field="wa_number" header="WA Admin" headerClass="table-header">
                <template #body="{data}">
                    <span class="text-xs">
                        {{ data.wa_number || '-' }}
                    </span>
                </template>
            </Column>

            <!-- STATUS -->
            <Column header="Status" headerClass="table-header" bodyClass="text-center">
                <template #body="{data}">
                    <span 
                        :class="[
                            'px-3 py-1 rounded-full text-xs font-bold',
                            data.status === 'online'
                                ? 'bg-green-500 text-white'
                                : 'bg-red-500 text-white'
                        ]"
                    >
                        {{ data.status === 'online' ? 'Online' : 'Offline' }}
                    </span>
                </template>
            </Column>

            <!-- SSL -->
            <Column header="SSL" headerClass="table-header" bodyClass="text-center">
                <template #body="{data}">
                    <i :class="data.use_ssl 
                        ? 'pi pi-check-circle text-green-400 text-xl' 
                        : 'pi pi-times-circle text-red-400 text-xl'"
                    ></i>
                </template>
            </Column>

            <!-- ACTION BUTTONS -->
            <Column header="Aksi" headerClass="table-header" bodyClass="text-center">
                <template #body="{data}">
                    <div class="flex gap-2 justify-center">
                        
                        <!-- BUTTON EDIT -->
                        <Button 
                            label="Edit"
                            icon="pi pi-pencil"
                            class="p-button-rounded p-button-info p-button-sm"
                            @click="openEditRouterModal(data)"
                        />

                        <!-- BUTTON HAPUS -->
                        <Button 
                            label="Hapus"
                            icon="pi pi-trash"
                            class="p-button-rounded p-button-danger p-button-sm"
                            @click="confirmDeleteRouter(data.id)"
                        />

                    </div>
                </template>
            </Column>

            <template #empty>
                <div class="text-center py-5 text-gray-400">
                    Tidak ada router terdaftar. Tambahkan router baru.
                </div>
            </template>

        </DataTable>

        <!-- Dialog Tambah/Edit Router -->
        <AddRouterDialog
            :visible="routerDialog"
            :newRouter="newRouter"
            :isSaving="isSaving"
            @update:visible="routerDialog = $event"
            @save="saveRouter"
        />

        <!-- Dialog Hapus -->
        <ConfirmDialog 
            group="hapus"
            :draggable="false"
            :style="{ width: '30rem' }"
        >
            <template #message="{ message }">
                <div class="flex flex-col gap-3">
                    <div class="text-lg font-bold">Konfirmasi Hapus</div>
                    <p class="text-surface-400">
                        Apakah Anda yakin ingin menghapus router ini dari monitoring?
                    </p>
                </div>
            </template>

            <template #footer="{ acceptCallback, rejectCallback }">
                <Button label="Batal" class="p-button-text" @click="rejectCallback" />
                <Button label="Hapus" icon="pi pi-trash" class="p-button-danger" @click="acceptCallback" />
            </template>
        </ConfirmDialog>

        <Toast />

    </div>
</template>

<script setup>
import { useRouterLogic } from '@/layout/composables/useRouterLogic.js';

import DataTable from 'primevue/datatable';
import Column from 'primevue/column';
import Button from 'primevue/button';
import ConfirmDialog from 'primevue/confirmdialog';
import Toast from 'primevue/toast';

import AddRouterDialog from '@/components/router/AddRouterDialog.vue';

const { 
    routers,
    loading,
    routerDialog,
    newRouter,
    isSaving,
    openNewRouterModal,
    openEditRouterModal,
    saveRouter,
    confirmDeleteRouter
} = useRouterLogic();
</script>

<style scoped>
.table-header {
    font-weight: 600;
    font-size: 14px;
    text-align: center;
}

.custom-row {
    height: 52px;
}
</style>
