import { apiFetch } from "./client";

export const selectHousehold = (id: number) =>
  apiFetch(`/households/${id}/select`, { method: "POST" });

export const createInvite = (householdId: number) =>
  apiFetch(`/households/${householdId}/invites`, { method: "POST" });

export type Household = { id: number; name: string; time_zone: string };

export const getHousehold = (id: number) => apiFetch(`/households/${id}`);

export const updateHousehold = (
  id: number,
  body: { name?: string; time_zone?: string },
) => apiFetch(`/households/${id}`, { method: "PATCH", body });

export const getTimeZones = () => apiFetch("/time-zones");
