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
        Monorepo scaffold is ready. Queue join and live token screens will live
        at <code className="rounded bg-zinc-100 px-1">/q/[slug]</code> during
        implementation.
      </p>
    </main>
  );
}