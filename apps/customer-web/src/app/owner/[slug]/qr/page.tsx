import { QrStandee } from "@/components/qr-standee";
import { fetchVenue } from "@/lib/api";
import { venueJoinUrl } from "@/lib/site-url";

type Props = {
  params: Promise<{ slug: string }>;
};

export default async function OwnerQrKitPage({ params }: Props) {
  const { slug } = await params;
  const venue = await fetchVenue(slug);

  if (!venue) {
    return (
      <main className="mx-auto max-w-lg px-6 py-12">
        <h1 className="text-xl font-semibold">Venue not found</h1>
        <p className="mt-2 text-sm text-zinc-600">No venue for slug `{slug}`.</p>
      </main>
    );
  }

  const joinUrl = venueJoinUrl(slug);

  return (
    <main className="min-h-screen bg-zinc-50 px-4 print:bg-white print:p-0">
      <QrStandee venueName={venue.name} joinUrl={joinUrl} />
    </main>
  );
}