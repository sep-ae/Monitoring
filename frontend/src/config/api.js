const API_ROOT = import.meta.env.VITE_API_ROOT;
const API_MONITOR_PATH = import.meta.env.VITE_API_MONITOR_PATH;

export const API_ENDPOINTS = {
    // Endpoint Management Router
    ROUTERS: `${API_ROOT}/api/routers`,
    
    // Fungsi untuk membuat URL Monitoring berdasarkan ID
    MONITOR_SYSTEM: (id) => `${API_ROOT}${API_MONITOR_PATH}${id}/system`,
    MONITOR_ATTACKS: (id) => `${API_ROOT}${API_MONITOR_PATH}${id}/attacks`,
};