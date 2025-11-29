<script setup>
import Dialog from 'primevue/dialog';
import InputText from 'primevue/inputtext';
import Checkbox from 'primevue/checkbox';
import Button from 'primevue/button';
import Avatar from 'primevue/avatar';

import { defineProps, defineEmits } from 'vue';

const props = defineProps({
    visible: Boolean,
    newRouter: Object,
    isSaving: Boolean
});

const emit = defineEmits(['update:visible', 'save']);

// Close dialog
const closeDialog = () => {
    emit("update:visible", false);
};
</script>

<template>
    <Dialog 
        :visible="props.visible"
        :closable="true"
        modal
        @hide="closeDialog"
        :style="{ width: '40rem' }"
        class="rounded-xl"
    >

        <!-- HEADER -->
        <template #header>
            <div class="flex items-center gap-3">
                <Avatar 
                    icon="pi pi-server"
                    shape="circle"
                    class="bg-primary text-white"
                />
                <span class="font-bold text-lg">
                    {{ props.newRouter.id ? 'Edit Router MikroTik' : 'Tambah Router MikroTik' }}
                </span>
            </div>
        </template>

        <!-- DESCRIPTION -->
        <p class="text-surface-500 dark:text-surface-400 mb-5">
            Silakan isi informasi router dengan lengkap.
        </p>

        <!-- FORM -->
        <div class="mb-4">
            <label class="font-semibold block mb-1">Nama Router</label>
            <InputText 
                v-model="props.newRouter.name"
                placeholder="Contoh: R-Gateway Kampus"
                class="w-full"
            />
        </div>

        <div class="mb-4">
            <label class="font-semibold block mb-1">IP Address</label>
            <InputText 
                v-model="props.newRouter.host"
                placeholder="192.168.100.1"
                class="w-full"
            />
        </div>

        <div class="grid gap-4 grid-cols-2 mb-4">
            <div>
                <label class="font-semibold block mb-1">Username</label>
                <InputText 
                    v-model="props.newRouter.username"
                    class="w-full"
                />
            </div>

            <div>
                <label class="font-semibold block mb-1">Password</label>
                <InputText 
                    type="password"
                    v-model="props.newRouter.password"
                    class="w-full"
                />
            </div>
        </div>

        <!-- === FIELD BARU: NOMOR WHATSAPP ADMIN === -->
        <div class="mb-4">
            <label class="font-semibold block mb-1">Nomor WhatsApp Admin</label>
            <InputText 
                v-model="props.newRouter.wa_number"
                placeholder="Contoh: 6281234567890"
                class="w-full"
            />
            <small class="text-gray-400">Format: 628xxxx (tanpa +)</small>
        </div>

        <div class="flex items-center gap-3 mb-3">
            <Checkbox v-model="props.newRouter.use_ssl" binary />
            <label class="font-medium select-none cursor-pointer">
                Gunakan SSL (Port 8729)
            </label>
        </div>

        <small class="text-gray-400">Jika SSL dimatikan → otomatis memakai port 8728.</small>

        <!-- FOOTER -->
        <template #footer>
            <Button 
                label="Batal" 
                text 
                icon="pi pi-times"
                class="p-button-text"
                @click="closeDialog"
            />

            <Button 
                label="Simpan Router"
                icon="pi pi-check"
                :loading="props.isSaving"
                @click="emit('save')"
            />
        </template>

    </Dialog>
</template>

<style scoped>
.p-dialog .p-dialog-header {
    padding-bottom: 0.5rem !important;
}

.p-dialog .p-dialog-content {
    padding-top: 1rem !important;
}
</style>
