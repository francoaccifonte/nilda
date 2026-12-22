import type { Language } from "../i18n";
import { apiFetch } from "./client";

export type Membership = {
  id: number;
  name: string;
  role: string;
  time_zone: string;
};

export type Me = {
  email: string;
  language: Language;
  /** The active household; null until one of several is picked. */
  household: Membership | null;
  households: Membership[];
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
