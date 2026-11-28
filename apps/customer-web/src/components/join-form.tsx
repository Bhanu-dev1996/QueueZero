"use client";

import { useState } from "react";

type Props = {
  venueName: string;
  disabled?: boolean;
  onSubmit: (data: { name: string; phone: string }) => Promise<void>;
};

export function JoinForm({ venueName, disabled, onSubmit }: Props) {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await onSubmit({ name: name.trim(), phone: phone.trim() });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex w-full flex-col gap-4">
      <p className="text-sm text-zinc-600">
        Join the queue at <span className="font-medium text-zinc-900">{venueName}</span>
      </p>
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium text-zinc-800">Your name</span>
        <input
          required
          maxLength={200}
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="rounded-lg border border-zinc-200 px-3 py-2.5 text-base outline-none ring-teal-600 focus:ring-2"
          placeholder="e.g. Bhanu"
          disabled={disabled || loading}
        />
      </label>
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium text-zinc-800">Phone / WhatsApp</span>
        <input
          required
          inputMode="tel"
          maxLength={32}
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          className="rounded-lg border border-zinc-200 px-3 py-2.5 text-base outline-none ring-teal-600 focus:ring-2"
          placeholder="10-digit mobile number"
          disabled={disabled || loading}
        />
      </label>
      {error ? (
        <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-800" role="alert">
          {error}
        </p>
      ) : null}
      <button
        type="submit"
        disabled={disabled || loading}
        className="rounded-xl bg-teal-700 px-4 py-3 text-base font-semibold text-white disabled:opacity-50"
      >
        {loading ? "Joining…" : "Get my token"}
      </button>
    </form>
  );
}