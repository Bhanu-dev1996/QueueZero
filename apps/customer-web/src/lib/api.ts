import type { NotificationChannel, TokenPublicView, VenuePublicInfo } from "./types";

export function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
}

export async function fetchVenue(slug: string): Promise<VenuePublicInfo | null> {
  const res = await fetch(`${apiBaseUrl()}/venues/${slug}`, {
    cache: "no-store",
  });
  if (!res.ok) return null;
  return res.json();
}

export async function joinQueue(
  slug: string,
  body: { name: string; phone: string; notification_channel: NotificationChannel }
): Promise<TokenPublicView> {
  const res = await fetch(`${apiBaseUrl()}/venues/${slug}/join`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail =
      typeof data.detail === "string"
        ? data.detail
        : "Could not join the queue. Please try again.";
    throw new Error(detail);
  }
  return data;
}

export function tokenStreamUrl(tokenId: string): string {
  return `${apiBaseUrl()}/tokens/${tokenId}/stream`;
}

export function storageKey(slug: string): string {
  return `queuezero:token:${slug}`;
}

export async function leaveQueue(tokenId: string): Promise<TokenPublicView> {
  const res = await fetch(`${apiBaseUrl()}/tokens/${tokenId}/leave`, { method: "POST" });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Could not leave queue");
  }
  return data;
}

export async function rejoinQueue(tokenId: string): Promise<TokenPublicView> {
  const res = await fetch(`${apiBaseUrl()}/tokens/${tokenId}/rejoin`, { method: "POST" });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Could not rejoin");
  }
  return data;
}

export async function createVenue(
  ownerKey: string,
  body: {
    name: string;
    slug: string;
    category: string;
    average_service_minutes: number;
    timezone?: string;
    opens_at?: string | null;
    closes_at?: string | null;
  }
) {
  const res = await fetch(`${apiBaseUrl()}/owner/venues`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Owner-Key": ownerKey,
    },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Create failed");
  }
  return data;
}

export async function updateNotificationChannel(
  tokenId: string,
  notification_channel: NotificationChannel
): Promise<TokenPublicView> {
  const res = await fetch(`${apiBaseUrl()}/tokens/${tokenId}/notification-channel`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ notification_channel }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Update failed");
  }
  return data;
}