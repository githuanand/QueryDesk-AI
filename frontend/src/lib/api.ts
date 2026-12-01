
import axios from "axios";
import type {
  AxiosError,
  InternalAxiosRequestConfig,
} from "axios";


// ============================================================
// 1. API CONFIGURATION
// ============================================================

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:8000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

// ============================================================
// 2. REQUEST INTERCEPTOR
// Attach JWT access token to authenticated requests.
// ============================================================

api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    if (typeof window !== "undefined") {
      const accessToken = localStorage.getItem("access_token");

      if (accessToken) {
        config.headers.Authorization = `Bearer ${accessToken}`;
      }
    }

    return config;
  },
  (error: AxiosError) => Promise.reject(error)
);

// ============================================================
// 3. RESPONSE INTERCEPTOR
// Handle authentication errors.
// ============================================================

api.interceptors.response.use(
  (response) => response,

  async (error: AxiosError) => {
    if (error.response?.status === 401) {
      if (typeof window !== "undefined") {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");

        // Redirect to login when authentication expires.
        if (window.location.pathname !== "/") {
          window.location.href = "/";
        }
      }
    }

    return Promise.reject(error);
  }
);

// ============================================================
// 4. API ERROR HELPER
// Extract readable error messages from Django responses.
// ============================================================

export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data;

    if (typeof data === "string") {
      return data;
    }

    if (data && typeof data === "object") {
      const detail = data.detail;

      if (typeof detail === "string") {
        return detail;
      }

      const message = data.message;

      if (typeof message === "string") {
        return message;
      }

      return Object.entries(data)
        .map(([field, value]) => {
          const text = Array.isArray(value)
            ? value.join(", ")
            : String(value);

          return `${field}: ${text}`;
        })
        .join(" | ");
    }

    if (error.code === "ECONNABORTED") {
      return "Request timed out. Please try again.";
    }

    if (!error.response) {
      return "Unable to connect to Django server. Check whether the backend is running.";
    }
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "An unexpected error occurred.";
}

// ============================================================
// 5. API ENDPOINT CONSTANTS
// ============================================================

export const API_ENDPOINTS = {
  // Authentication
  LOGIN: "/accounts/login/",
  CHANGE_PASSWORD: "/accounts/change-password/",
  REFRESH_TOKEN: "/accounts/token/refresh/",

  // Employee management
  EMPLOYEES: "/accounts/employees/",
  CREATE_EMPLOYEE: "/accounts/employees/create/",

  // Customers
  CUSTOMERS: "/tickets/customers/",

  // Tickets
  TICKETS: "/tickets/",
} as const;

// ============================================================
// 6. EXPORT AXIOS INSTANCE
// ============================================================

export default api;
