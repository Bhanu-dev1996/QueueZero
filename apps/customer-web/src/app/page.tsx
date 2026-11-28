export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center gap-4 px-6 py-12">
      <p className="text-sm font-medium uppercase tracking-wide text-zinc-500">
        Setup
      </p>
      <h1 className="text-3xl font-semibold tracking-tight text-zinc-900">
        QueueZero — customer web
      </h1>
      <p className="text-zinc-600">
        Customer join + live token are on{" "}
        <a
          href="/q/clinic-kukatpally-01"
          className="font-medium text-teal-700 underline"
        >
          /q/clinic-kukatpally-01
        </a>{" "}
        (API must be running).
      </p>
      <p className="text-zinc-600">
        Owner QR standee (O-05):{" "}
        <a
          href="/owner/clinic-kukatpally-01/qr"
          className="font-medium text-teal-700 underline"
        >
          /owner/clinic-kukatpally-01/qr
        </a>
      </p>
    </main>
  );
}