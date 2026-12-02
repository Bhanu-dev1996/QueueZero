"use client";

import Link from "next/link";
import { useState } from "react";

import { createVenue } from "@/lib/api";

const CATEGORIES = ["clinic", "lab", "salon"] as const;

export default function OwnerSetupPage() {
  const [ownerKey, setOwnerKey] = useState("");
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [category, setCategory] = useState<(typeof CATEGORIES)[number]>("clinic");
  const [opensAt, setOpensAt] = useState("09:00");
  const [closesAt, setClosesAt] = useState("18:00");
  const [error, setError] = useState<string | null>(null);
  const [created, setCreated] = useState<{ slug: string; name: string } | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const venue = await createVenue(ownerKey, {
        name,
        slug: slug.toLowerCase().trim(),
        category,
        average_service_minutes: 8,
        timezone: "Asia/Kolkata",
        opens_at: opensAt,
        closes_at: closesAt,
      });
      setCreated({ slug: venue.slug, name: venue.name });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed");
    } finally {
      setLoading(false);
    }
  }

  if (created) {
    return (
      <main className="mx-auto max-w-md px-6 py-12">
        <h1 className="text-xl font-semibold">Venue created</h1>
        <p className="mt-3 text-sm text-zinc-600">
          {created.name} — <span className="font-mono">{created.slug}</span>
        </p>
        <ul className="mt-6 list-inside list-disc text-sm text-teal-800">
          <li>
            <Link href={`/q/${created.slug}`}>Customer join</Link>
          </li>
          <li>
            <Link href={`/owner/${created.slug}/qr`}>Print QR standee</Link>
          </li>
        </ul>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-md px-6 py-12">
      <h1 className="text-xl font-semibold text-zinc-900">New venue (owner)</h1>
      <p className="mt-2 text-sm text-zinc-600">
        Requires <code className="text-xs">OWNER_API_KEY</code> on the API. Use lowercase slug
        with hyphens only.
      </p>
      <form onSubmit={onSubmit} className="mt-8 flex flex-col gap-4">
        <label className="flex flex-col gap-1 text-sm">
          Owner API key
          <input
            type="password"
            required
            value={ownerKey}
            onChange={(e) => setOwnerKey(e.target.value)}
            className="rounded-lg border border-zinc-200 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Venue name
          <input
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="rounded-lg border border-zinc-200 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Slug (for QR URL)
          <input
            required
            pattern="[a-z0-9][a-z0-9-]*[a-z0-9]"
            value={slug}
            onChange={(e) => setSlug(e.target.value)}
            className="rounded-lg border border-zinc-200 px-3 py-2 font-mono text-sm"
          />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          Category
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value as (typeof CATEGORIES)[number])}
            className="rounded-lg border border-zinc-200 px-3 py-2"
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col gap-1 text-sm">
            Opens (HH:MM)
            <input
              value={opensAt}
              onChange={(e) => setOpensAt(e.target.value)}
              className="rounded-lg border border-zinc-200 px-3 py-2"
            />
          </label>
          <label className="flex flex-col gap-1 text-sm">
            Closes (HH:MM)
            <input
              value={closesAt}
              onChange={(e) => setClosesAt(e.target.value)}
              className="rounded-lg border border-zinc-200 px-3 py-2"
            />
          </label>
        </div>
        {error ? <p className="text-sm text-red-700">{error}</p> : null}
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-teal-700 py-2.5 text-sm font-medium text-white disabled:opacity-60"
        >
          {loading ? "Creating…" : "Create venue"}
        </button>
      </form>
    </main>
  );
}