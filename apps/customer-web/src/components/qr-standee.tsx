"use client";

import QRCode from "react-qr-code";

type Props = {
  venueName: string;
  joinUrl: string;
};

export function QrStandee({ venueName, joinUrl }: Props) {
  return (
    <motionlessWrapper>
      <article className="qr-standee mx-auto flex max-w-md flex-col items-center gap-6 rounded-2xl border border-zinc-200 bg-white p-8 text-center shadow-sm">
        <header className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-widest text-teal-700">
            QueueZero
          </p>
          <h1 className="text-2xl font-bold text-zinc-900">{venueName}</h1>
          <p className="text-sm text-zinc-600">Scan to join the queue — no app install</p>
        </header>

        <div className="rounded-xl bg-white p-3 ring-2 ring-zinc-900">
          <QRCode value={joinUrl} size={200} level="M" />
        </div>

        <p className="break-all font-mono text-[10px] text-zinc-500">{joinUrl}</p>

        <ol className="w-full space-y-3 text-left text-sm text-zinc-800">
          <li className="flex gap-3">
            <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-teal-700 text-sm font-bold text-white">
              1
            </span>
            <span>Scan this QR with your phone camera</span>
          </li>
          <li className="flex gap-3">
            <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-teal-700 text-sm font-bold text-white">
              2
            </span>
            <span>Enter your name and mobile number</span>
          </li>
          <li className="flex gap-3">
            <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-teal-700 text-sm font-bold text-white">
              3
            </span>
            <span>Wait for the alert when you are almost up (about 2 spots away)</span>
          </li>
        </ol>
      </article>

      <div className="no-print mx-auto mt-6 flex max-w-md justify-center gap-3">
        <button
          type="button"
          onClick={() => window.print()}
          className="rounded-xl bg-teal-700 px-5 py-2.5 text-sm font-semibold text-white"
        >
          Print A5 standee
        </button>
        <a
          href={joinUrl}
          className="rounded-xl border border-zinc-300 px-5 py-2.5 text-sm font-semibold text-zinc-800"
        >
          Open join link
        </a>
      </div>

      <p className="no-print mx-auto mt-4 max-w-md text-center text-xs text-zinc-500">
        Before printing for reception: set{" "}
        <code className="rounded bg-zinc-100 px-1">NEXT_PUBLIC_SITE_URL</code> to
        the URL phones can reach (e.g. your domain or LAN IP), not localhost.
      </p>
    </motionlessWrapper>
  );
}

function motionlessWrapper({ children }: { children: React.ReactNode }) {
  return <div className="py-8">{children}</div>;
}