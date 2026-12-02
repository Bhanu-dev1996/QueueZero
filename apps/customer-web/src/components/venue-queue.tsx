"use client";

import { useCallback, useEffect, useState } from "react";

import { joinQueue, storageKey } from "@/lib/api";
import type { TokenPublicView, VenuePublicInfo } from "@/lib/types";

import { JoinForm } from "./join-form";
import { TokenPass } from "./token-pass";

type Props = {
  slug: string;
  venue: VenuePublicInfo;
};

export function VenueQueue({ slug, venue }: Props) {
  const [tokenId, setTokenId] = useState<string | null>(null);
  const [tokenView, setTokenView] = useState<TokenPublicView | null>(null);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(storageKey(slug));
    if (saved) setTokenId(saved);
    setHydrated(true);
  }, [slug]);

  useEffect(() => {
    if (!tokenId || tokenView) return;

    let cancelled = false;
    (async () => {
      const base = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
      const res = await fetch(`${base}/tokens/${tokenId}`);
      if (cancelled) return;
      if (res.ok) {
        setTokenView(await res.json());
      } else {
        localStorage.removeItem(storageKey(slug));
        setTokenId(null);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [tokenId, tokenView, slug]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams(window.location.search);
    const fromQuery = params.get("token");
    if (fromQuery) {
      setTokenId(fromQuery);
      localStorage.setItem(storageKey(slug), fromQuery);
    }
  }, [slug]);

  const handleJoin = useCallback(
    async (body: {
      name: string;
      phone: string;
      notification_channel: import("@/lib/types").NotificationChannel;
    }) => {
      const view = await joinQueue(slug, body);
      localStorage.setItem(storageKey(slug), view.id);
      setTokenId(view.id);
      setTokenView(view);
    },
    [slug]
  );

  if (!hydrated) {
    return <p className="text-sm text-zinc-500">Loading…</p>;
  }

  if (!venue.accepting_joins && !tokenId) {
    const hours =
      venue.opens_at && venue.closes_at
        ? ` (${venue.opens_at}–${venue.closes_at} ${venue.timezone})`
        : "";
    return (
      <p className="rounded-lg bg-zinc-100 px-4 py-3 text-sm text-zinc-700">
        {venue.closed_reason ?? `${venue.name} is closed right now.`}
        {hours}
      </p>
    );
  }

  if (tokenId && tokenView) {
    return (
      <TokenPass
        slug={slug}
        initial={tokenView}
        tokenId={tokenId}
        onTokenChange={(nextId, view) => {
          setTokenId(nextId);
          setTokenView(view);
        }}
      />
    );
  }

  return (
    <JoinForm
      venueName={venue.name}
      onSubmit={handleJoin}
    />
  );
}