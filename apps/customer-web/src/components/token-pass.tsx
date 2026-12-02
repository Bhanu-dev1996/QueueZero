"use client";

import { useCallback, useEffect, useState } from "react";

import { leaveQueue, rejoinQueue, storageKey, tokenStreamUrl, updateNotificationChannel } from "@/lib/api";
import type { NotificationChannel, TokenPublicView, TokenStatus } from "@/lib/types";

function statusMessage(status: TokenStatus): string | null {
  if (status === "held" || status === "no_show") {
    return "Your token is on hold. Please check with reception.";
  }
  if (status === "done") {
    return "Your visit is complete. Thank you!";
  }
  if (status === "serving") {
    return "You are being served now.";
  }
  if (status === "left") {
    return "You left the queue. You can rejoin to get a new token.";
  }
  return null;
}

function alertLabel(view: TokenPublicView): string {
  if (view.status === "held" || view.status === "no_show" || view.status === "done") {
    return "—";
  }
  if (view.alert_sent || view.two_spots_away) {
    const via =
      view.notification_channel === "browser"
        ? "on this screen"
        : `via ${view.notification_channel}`;
  return view.alert_sent
      ? `2-spot alert sent (${via})`
      : `Almost your turn — watch ${via}`;
  }
  return "We'll alert you when you're ~2 spots away";
}

type Props = {
  initial: TokenPublicView;
  tokenId: string;
  slug: string;
  onTokenChange?: (nextId: string, view: TokenPublicView) => void;
};

export function TokenPass({ initial, tokenId, slug, onTokenChange }: Props) {
  const [view, setView] = useState<TokenPublicView>(initial);
  const [live, setLive] = useState(true);
  const [channelLoading, setChannelLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    const url = tokenStreamUrl(tokenId);
    const source = new EventSource(url);

    const onToken = (event: MessageEvent) => {
      try {
        const next = JSON.parse(event.data) as TokenPublicView;
        setView(next);
        setLive(true);
        maybeBrowserAlert(next);
      } catch {
        /* ignore */
      }
    };

    source.addEventListener("token_state", onToken);
    source.onerror = () => setLive(false);

    return () => source.close();
  }, [tokenId]);

  const maybeBrowserAlert = useCallback((v: TokenPublicView) => {
    if (
      v.notification_channel !== "browser" ||
      !v.two_spots_away ||
      typeof Notification === "undefined"
    ) {
      return;
    }
    if (Notification.permission === "granted") {
      new Notification(`${v.venue_name}`, {
        body: `${v.display_code}: You're about 2 spots away. Please head over.`,
      });
    }
  }, []);

  useEffect(() => {
    maybeBrowserAlert(view);
  }, [view, maybeBrowserAlert]);

  async function onLeave() {
    if (!confirm("Leave the queue and free your spot?")) return;
    setActionLoading(true);
    try {
      const updated = await leaveQueue(tokenId);
      setView(updated);
    } finally {
      setActionLoading(false);
    }
  }

  async function onRejoin() {
    setActionLoading(true);
    try {
      const updated = await rejoinQueue(tokenId);
      localStorage.setItem(storageKey(slug), updated.id);
      onTokenChange?.(updated.id, updated);
      setView(updated);
    } finally {
      setActionLoading(false);
    }
  }

  async function onChannelChange(channel: NotificationChannel) {
    setChannelLoading(true);
    try {
      const updated = await updateNotificationChannel(tokenId, channel);
      setView(updated);
      if (channel === "browser" && typeof Notification !== "undefined") {
        await Notification.requestPermission();
      }
    } finally {
      setChannelLoading(false);
    }
  }

  const note = statusMessage(view.status);
  const wait =
    view.status === "waiting" || view.status === "alerted"
      ? `~${view.estimated_wait_minutes} mins`
      : "—";

  const showTurnBanner =
    (view.two_spots_away || view.alert_sent) &&
    (view.status === "waiting" || view.status === "alerted");

  return (
    <motionlessPass>
      <header className="flex items-center justify-between text-xs text-zinc-500">
        <span>{view.venue_name}</span>
        <span className={live ? "text-teal-700" : "text-amber-600"}>
          {live ? "Live" : "Reconnecting…"}
        </span>
      </header>

      {showTurnBanner ? (
        <p className="rounded-xl bg-teal-700 px-4 py-3 text-center text-sm font-medium text-white">
          You&apos;re about 2 spots away — please head toward reception.
        </p>
      ) : null}

      <section className="grid gap-4 rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm">
        <Metric label="Your token" value={view.display_code} large />
        <Metric label="Now serving" value={view.now_serving_code ?? "—"} />
        <Metric label="Estimated wait" value={wait} />
        <Metric label="Alert status" value={alertLabel(view)} small />
      </section>

      <fieldset
        className="flex flex-col gap-2 rounded-xl border border-zinc-200 bg-zinc-50 p-4 text-sm"
        disabled={channelLoading}
      >
        <legend className="px-1 font-medium text-zinc-800">Notify me via</legend>
        {(
          [
            ["whatsapp", "WhatsApp"],
            ["sms", "SMS"],
            ["browser", "This screen"],
          ] as const
        ).map(([value, label]) => (
          <label key={value} className="flex items-center gap-2">
            <input
              type="radio"
              name="notify-channel"
              checked={view.notification_channel === value}
              onChange={() => onChannelChange(value)}
            />
            {label}
          </label>
        ))}
      </fieldset>

      {view.people_ahead > 0 &&
      (view.status === "waiting" || view.status === "alerted") ? (
        <p className="text-center text-sm text-zinc-600">
          {view.people_ahead}{" "}
          {view.people_ahead === 1 ? "person" : "people"} ahead of you
        </p>
      ) : null}

      {note ? (
        <p className="rounded-lg bg-amber-50 px-3 py-2 text-center text-sm text-amber-900">
          {note}
        </p>
      ) : null}

      {(view.status === "waiting" || view.status === "alerted") ? (
        <button
          type="button"
          disabled={actionLoading}
          onClick={onLeave}
          className="rounded-lg border border-zinc-300 px-4 py-2.5 text-sm font-medium text-zinc-700"
        >
          Leave queue
        </button>
      ) : null}

      {view.status === "left" ? (
        <button
          type="button"
          disabled={actionLoading}
          onClick={onRejoin}
          className="rounded-lg bg-teal-700 px-4 py-2.5 text-sm font-medium text-white"
        >
          Rejoin queue
        </button>
      ) : null}
    </motionlessPass>
  );
}

function motionlessPass({ children }: { children: React.ReactNode }) {
  return <div className="flex w-full flex-col gap-5">{children}</div>;
}

function Metric({
  label,
  value,
  large,
  small,
}: {
  label: string;
  value: string;
  large?: boolean;
  small?: boolean;
}) {
  return (
    <div className="flex flex-col gap-0.5">
      <span className="text-xs font-medium uppercase tracking-wide text-zinc-500">
        {label}
      </span>
      <span
        className={
          large
            ? "font-mono text-4xl font-semibold text-teal-800"
            : small
              ? "text-sm text-zinc-700"
              : "font-mono text-2xl font-semibold text-zinc-900"
        }
      >
        {value}
      </span>
    </div>
  );
}