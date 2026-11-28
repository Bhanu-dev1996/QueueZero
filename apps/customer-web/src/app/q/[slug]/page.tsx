import { VenueQueue } from "@/components/venue-queue";
import { fetchVenue } from "@/lib/api";

type Props = {
  params: Promise<{ slug: string }>;
};

export default async function VenueQueuePage({ params }: Props) {
  const { slug } = await params;
  const venue = await fetchVenue(slug);

  if (!venue) {
    return (
      <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center px-6 py-12">
        <h1 className="text-xl font-semibold text-zinc-900">Venue not found</h1>
        <p className="mt-2 text-sm text-zinc-600">
          No queue for <span className="font-mono">{slug}</span>. Check the QR code
          or ask reception.
        </p>
      </main>
    );
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-lg flex-col justify-center px-6 py-12">
      <h1 className="mb-6 text-center text-lg font-semibold text-zinc-900">
        QueueZero
      </h1>
      <VenueQueue slug={slug} venue={venue} />
    </main>
  );
}