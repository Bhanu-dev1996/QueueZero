/** Public base URL encoded in QR codes (use LAN IP or production domain when printing). */
export function publicSiteUrl(): string {
  if (process.env.NEXT_PUBLIC_SITE_URL) {
    return process.env.NEXT_PUBLIC_SITE_URL;
  }
  if (process.env.NEXT_PUBLIC_VERCEL_URL) {
    return `https://${process.env.NEXT_PUBLIC_VERCEL_URL}`;
  }
  return "http://localhost:3000";
}

export function venueJoinUrl(slug: string): string {
  return `${publicSiteUrl().replace(/\/$/, "")}/q/${slug}`;
}