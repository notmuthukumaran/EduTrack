
import axios from "axios";


const api = axios.create({

    baseURL: import.meta.env.VITE_API_BASE_URL || "/api/",

    withCredentials: true,

    headers: {

        Accept: "application/json",

        "Content-Type": "application/json",

    },

    timeout: 15000,

});


let csrfToken = null;


export function setCsrfToken(token) {

    csrfToken = token;

}


export async function getCsrfToken() {

    const response = await api.get("auth/csrf/");

    csrfToken = response.data.csrfToken;

    return csrfToken;

}


// ==================================================
// CSRF Request Interceptor
// ==================================================

api.interceptors.request.use(

    async (config) => {

        const method = config.method?.toUpperCase();

        const unsafeMethods = [

            "POST",

            "PUT",

            "PATCH",

            "DELETE",

        ];


        if (unsafeMethods.includes(method)) {

            if (!csrfToken) {

                await getCsrfToken();

            }

            config.headers["X-CSRFToken"] = csrfToken;

        }

        return config;

    },

    (error) => Promise.reject(error)

);


export default api;
