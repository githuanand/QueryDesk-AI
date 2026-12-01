
import api from "./api";
import { API_ENDPOINTS } from "./api";

// ============================================================
// 1. TYPES
// ============================================================

export interface LoginResponse {
  access: string;
  refresh: string;
  must_change_password: boolean;
}

export interface PasswordChangeRequest {
  old_password: string;
  new_password: string;
  confirm_password: string;
}

export interface PasswordChangeResponse {
  message: string;
  must_change_password: boolean;
}

// ============================================================
// 2. EMPLOYEE LOGIN
// ============================================================

export async function loginEmployee(
  username: string,
  password: string
): Promise<LoginResponse> {
  const response = await api.post<LoginResponse>(
    API_ENDPOINTS.LOGIN,
    {
      username,
      password,
    }
  );

  const data = response.data;

  if (typeof window !== "undefined") {
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
  }

  return data;
}

// ============================================================
// 3. EMPLOYEE LOGOUT
// ============================================================

export function logoutEmployee(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }
}

// ============================================================
// 4. AUTHENTICATION HELPERS
// ============================================================

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;

  return localStorage.getItem("access_token");
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;

  return localStorage.getItem("refresh_token");
}

export function isAuthenticated(): boolean {
  return Boolean(getAccessToken());
}

// ============================================================
// 5. CHANGE EMPLOYEE PASSWORD
// ============================================================

export async function changeEmployeePassword(
  payload: PasswordChangeRequest
): Promise<PasswordChangeResponse> {
  const response = await api.post<PasswordChangeResponse>(
    API_ENDPOINTS.CHANGE_PASSWORD,
    payload
  );

  return response.data;
}

// ============================================================
// 6. REFRESH ACCESS TOKEN
// ============================================================

export async function refreshAccessToken(): Promise<string> {
  const refresh = getRefreshToken();

  if (!refresh) {
    throw new Error("Refresh token not found. Please login again.");
  }

  const response = await api.post<{ access: string }>(
    API_ENDPOINTS.REFRESH_TOKEN,
    { refresh }
  );

  const newAccessToken = response.data.access;

  if (typeof window !== "undefined") {
    localStorage.setItem("access_token", newAccessToken);
  }

  return newAccessToken;
}
