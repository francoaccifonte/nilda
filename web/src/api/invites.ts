import type { Language } from "../i18n";
import { apiFetch } from "./client";

const path = (token: string) => `/invites/${encodeURIComponent(token)}`;

export const getInvite = (token: string) => apiFetch(path(token));

export const signUpWithInvite = (
  token: string,
  body: { email: string; password: string; language: Language },
) => apiFetch(`${path(token)}/signup`, { method: "POST", body });

export const acceptInvite = (token: string) =>
  apiFetch(`${path(token)}/accept`, { method: "POST" });
