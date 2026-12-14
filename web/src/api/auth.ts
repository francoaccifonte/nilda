import { apiFetch } from "./client";

export type Membership = { id: number; name: string; role: string };

export type Me = {
  email: string;
  /** The active household; null until one of several is picked. */
  household: Membership | null;
  households: Membership[];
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
