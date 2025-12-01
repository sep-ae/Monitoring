const API_ROOT = import.meta.env.VITE_API_ROOT;              
const API_MONITOR_PATH = import.meta.env.VITE_API_MONITOR_PATH;

const WA_ROOT = import.meta.env.VITE_WA_ROOT;
const WA_SECRET = import.meta.env.VITE_WA_SECRET;

export const API_ENDPOINTS = {
    // Router Management
    ROUTERS: `${API_ROOT}/api/routers`,

    // Dashboard Summary
    DASHBOARD_STATUS: `${API_ROOT}/api/status/dashboard`,

    // ================================
    //          RESOURCES
    // ================================
    SYSTEM_RESOURCE:   (id) => `${API_ROOT}${API_MONITOR_PATH}/${id}/system`,
    INTERFACE_LIST:    (id) => `${API_ROOT}${API_MONITOR_PATH}/${id}/interfaces`,
    SERVICES_LIST:     (id) => `${API_ROOT}${API_MONITOR_PATH}/${id}/services`,
    FULL_RESOURCE:     (id) => `${API_ROOT}${API_MONITOR_PATH}/${id}/full`,
    INTERFACE_TRAFFIC: (id, iface) =>
        `${API_ROOT}${API_MONITOR_PATH}/${id}/traffic?iface=${iface}`,
    TRAFFIC_TOTAL:     (id, iface) =>
        `${API_ROOT}${API_MONITOR_PATH}/${id}/traffic-total?iface=${iface}`,

    // ================================
    //          ATTACK LOGS
    // ================================
    ALL_ATTACKS: `${API_ROOT}/api/attacks`,
    ROUTER_ATTACKS: (id) => `${API_ROOT}/api/routers/${id}/attacks`,

    // ================================
    //          BLOCKED IP
    // ================================
    ALL_BLOCKED: `${API_ROOT}/api/blocked`,
    ROUTER_BLOCKED: (id) => `${API_ROOT}/api/routers/${id}/blocked`,

    // ================================
    //        WHATSAPP COUNT
    // ================================
    WA_COUNT: `${API_ROOT}/api/wa/count`,
};

export const WA_API = {
    STATUS: `${WA_ROOT}/status`,
    QR: `${WA_ROOT}/qr`,
    REFRESH: `${WA_ROOT}/refresh`,
    SECRET: WA_SECRET,
};
