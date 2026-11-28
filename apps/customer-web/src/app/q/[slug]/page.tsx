type Props = {
  params: Promise<{ slug: string }>;
};

export default async function VenueQueuePage({ params }: Props) {
  const { slug } = await params;

  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center gap-3 px-6 py-12">
      <h1 className="text-2xl font-semibold text-zinc-900">QueueZero</h1>
      <p className="text-zinc-600">
        Venue <span className="font-mono text-sm">{slug}</span> — join and live
        token UI not built yet.
      </p>
    </main>
  );
}