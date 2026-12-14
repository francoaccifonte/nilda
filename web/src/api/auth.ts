import type { Language } from "../i18n";
import { apiFetch } from "./client";

export type Me = {
  email: string;
  language: Language;
  household: { id: number; name: string } | null;
};

export const csrf = () => apiFetch("/auth/csrf");

export const me = () => apiFetch("/auth/me");

export const updateMe = (body: { language: Language }) =>
  apiFetch("/auth/me", { method: "PATCH", body });

export const signUp = (body: {
  email: string;
  password: string;
  household_name: string;
  language: Language;
}) => apiFetch("/auth/signup", { method: "POST", body });

export const logIn = (body: { email: string; password: string }) =>
  apiFetch("/auth/login", { method: "POST", body });

export const logOut = () => apiFetch("/auth/logout", { method: "POST" });
