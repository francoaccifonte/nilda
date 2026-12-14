import { apiFetch } from "./client";

export type Me = {
  email: string;
  household: { id: number; name: string } | null;
};

export const csrf = () => apiFetch("/auth/csrf");

export const me = () => apiFetch("/auth/me");

export const signUp = (body: {
  email: string;
  password: string;
  household_name: string;
}) => apiFetch("/auth/signup", { method: "POST", body });

export const logIn = (body: { email: string; password: string }) =>
  apiFetch("/auth/login", { method: "POST", body });

export const logOut = () => apiFetch("/auth/logout", { method: "POST" });
