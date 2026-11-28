export type TokenStatus =
  | "waiting"
  | "alerted"
  | "serving"
  | "held"
  | "done"
  | "no_show";

export type NotificationChannel = "whatsapp" | "sms" | "browser";

export type VenuePublicInfo = {
  slug: string;
  name: string;
  category: string;
  is_open: boolean;
  average_service_minutes: number;
};

export type TokenPublicView = {
  id: string;
  display_code: string;
  status: TokenStatus;
  people_ahead: number;
  now_serving_code: string | null;
  estimated_wait_minutes: number;
  venue_name: string;
  venue_slug: string;
  notification_channel: NotificationChannel;
  alert_sent: boolean;
  confirmation_sent: boolean;
  two_spots_away: boolean;
};