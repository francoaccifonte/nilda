import { apiFetch } from "./client";

export const selectHousehold = (id: number) =>
  apiFetch(`/households/${id}/select`, { method: "POST" });

export const createInvite = (householdId: number) =>
  apiFetch(`/households/${householdId}/invites`, { method: "POST" });
