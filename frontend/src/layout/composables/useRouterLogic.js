import { ref, onMounted } from 'vue';
import axios from 'axios';
import { useConfirm } from "primevue/useconfirm";
import { useToast } from "primevue/usetoast";
import { useRouter } from "vue-router";
import { API_ENDPOINTS } from '@/config/api.js';

export function useRouterLogic() {

    const routers = ref([]);
    const loading = ref(true);
    const routerDialog = ref(false);
    const isSaving = ref(false);
    const isEdit = ref(false);

    const newRouter = ref({
        id: null,
        name: '',
        host: '',
        username: '',
        password: '',
        port: 8728,
        use_ssl: false,
        wa_number: ''    // ← TAMBAHAN
    });

    const confirm = useConfirm();
    const toast = useToast();
    const router = useRouter();

    const fetchRouters = async () => {
        loading.value = true;
        try {
            const res = await axios.get(API_ENDPOINTS.ROUTERS);
            routers.value = res.data;
        } catch (err) {
            toast.add({
                severity: 'error',
                summary: 'Error',
                detail: 'Gagal memuat router dari Backend',
                life: 3000
            });
        }
        loading.value = false;
    };

    const openNewRouterModal = () => {
        newRouter.value = {
            id: null,
            name: '',
            host: '',
            username: '',
            password: '',
            port: 8728,
            use_ssl: false,
            wa_number: ''    // ← TAMBAHAN
        };
        isEdit.value = false;
        routerDialog.value = true;
    };

    const openEditRouterModal = (routerData) => {
        newRouter.value = { ...routerData };  // termasuk wa_number
        isEdit.value = true;
        routerDialog.value = true;
    };

    const hideDialog = () => {
        routerDialog.value = false;
        isEdit.value = false;
    };

    const saveRouter = async () => {

        if (!newRouter.value.name || !newRouter.value.host || !newRouter.value.username || !newRouter.value.password) {
            toast.add({
                severity: 'warn',
                summary: 'Lengkapi Data',
                detail: 'Semua field wajib diisi!',
                life: 3000
            });
            return;
        }

        isSaving.value = true;
        newRouter.value.port = newRouter.value.use_ssl ? 8729 : 8728;

        try {
            if (isEdit.value) {
                // UPDATE
                await axios.put(`${API_ENDPOINTS.ROUTERS}/${newRouter.value.id}`, newRouter.value);
                toast.add({ severity: 'success', summary: 'Berhasil', detail: 'Router berhasil diperbarui', life: 2500 });
            } else {
                // ADD
                await axios.post(API_ENDPOINTS.ROUTERS, newRouter.value);
                toast.add({ severity: 'success', summary: 'Berhasil', detail: 'Router berhasil ditambahkan', life: 2500 });
            }

            fetchRouters();
            hideDialog();

        } catch (error) {
            toast.add({ severity: 'error', summary: 'Gagal', detail: 'Operasi gagal, coba lagi!', life: 4500 });
        }

        isSaving.value = false;
    };

    const confirmDeleteRouter = (id) => {
        confirm.require({
            group: 'hapus',
            message: 'Apakah Anda yakin ingin menghapus router ini?',
            header: 'Konfirmasi Hapus',
            icon: 'pi pi-exclamation-triangle',
            accept: async () => {
                try {
                    await axios.delete(`${API_ENDPOINTS.ROUTERS}/${id}`);
                    toast.add({ severity: 'success', summary: 'Dihapus', detail: 'Router berhasil dihapus', life: 2500 });
                    fetchRouters();
                } catch (err) {
                    toast.add({ severity: 'error', summary: 'Gagal', detail: 'Gagal menghapus router', life: 3000 });
                }
            }
        });
    };

    const monitorRouter = (id) => {
        router.push({ path: "/", query: { routerId: id } });
    };

    onMounted(() => {
        fetchRouters();
        setInterval(fetchRouters, 60000);
    });

    return {
        routers,
        loading,
        routerDialog,
        newRouter,
        isSaving,
        isEdit,
        fetchRouters,
        openNewRouterModal,
        openEditRouterModal,  
        hideDialog,
        saveRouter,
        confirmDeleteRouter,
        monitorRouter
    };
}
