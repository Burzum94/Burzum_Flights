const API_URL = "http://localhost:8000/api/v1";

async function apiRequest(endpoint, options = {}) {
    const token = localStorage.getItem("burzum_token");
    const headers = {
        "Content-Type": "application/json",
        ...(token ? { "Authorization": `Bearer ${token}` } : {}),
        ...options.headers
    };

    try {
        const response = await fetch(`${API_URL}${endpoint}`, {
            ...options,
            headers
        });

        if (response.status === 401) {
            localStorage.removeItem("burzum_token");
            localStorage.removeItem("burzum_role");
            localStorage.removeItem("burzum_username");
            window.location.href = "login.html";
            return null;
        }

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || "Error en la operación del sistema aeronáutico");
        }
        return data;
    } catch (error) {
        console.error("API Error:", error);
        throw error;
    }
}
