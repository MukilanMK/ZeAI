export type FarmerType =
  | "small_farmer" | "marginal_farmer" | "medium_farmer" | "organic_farmer"
  | "dairy_farmer" | "goat_farmer" | "poultry_farmer" | "beekeeper" | "home_garden_user";

export type UserRole = "farmer" | "expert" | "admin";

export interface User {
  id: string;
  full_name: string;
  email: string;
  phone?: string | null;
  role: UserRole;
  farmer_type?: FarmerType | null;
  preferred_language: string;
  state?: string | null;
  district?: string | null;
  village?: string | null;
  created_at: string;
}

export interface Farm {
  id: string;
  owner_id: string;
  name: string;
  area_acres: number;
  soil_type?: string | null;
  water_source?: string | null;
  state?: string | null;
  district?: string | null;
  village?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  farming_practice: "conventional" | "organic" | "integrated";
  created_at: string;
}

export interface CropRecord {
  id: string;
  farm_id: string;
  crop_name: string;
  variety?: string | null;
  season: string;
  sowing_date?: string | null;
  expected_harvest_date?: string | null;
  area_acres: number;
  status: "active" | "harvested" | "failed";
  yield_quantity_kg?: number | null;
}

export interface LivestockEntry {
  id: string;
  owner_id: string;
  animal_type: string;
  breed?: string | null;
  count: number;
  age_months?: number | null;
  avg_yield_per_day?: number | null;
  health_status: string;
  created_at: string;
}

export interface Recommendation {
  id: string;
  user_id: string;
  farm_id?: string | null;
  category: string;
  title: string;
  summary: string;
  reasoning_trace: Record<string, unknown>;
  practice_type: "organic" | "chemical" | "integrated";
  sustainability_score: number;
  sustainability_breakdown?: Record<string, number> | null;
  confidence: number;
  citations?: { title: string; source_org: string; score: number }[] | null;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: "user" | "assistant";
  input_mode: "voice" | "text";
  raw_text: string;
  detected_language?: string | null;
  intent?: string | null;
  entities?: Record<string, unknown> | null;
  response_text?: string | null;
  audio_url?: string | null;
  created_at: string;
}

export interface ChatSession {
  id: string;
  user_id: string;
  title: string;
  created_at: string;
}

export interface AssistantReply {
  session_id: string;
  message: ChatMessage;
  recommendation: Recommendation | null;
  pipeline_trace: { steps: { stage: string; output: unknown; confidence?: number; language?: string }[] };
}

export interface WeatherData {
  location_key: string;
  current: { temp_c: number; humidity_pct: number; condition: string; wind_kmh: number; rainfall_mm: number };
  forecast: { date: string; temp_c: number; condition: string; rain_probability_pct: number }[];
  alerts?: string[] | null;
  fetched_at: string;
  source: string;
}

export interface MarketPrice {
  id: string;
  commodity: string;
  variety?: string | null;
  market_name: string;
  state: string;
  district?: string | null;
  min_price: number;
  max_price: number;
  modal_price: number;
  unit: string;
  price_date: string;
  source: string;
}

export interface Scheme {
  id: string;
  name: string;
  level: string;
  state?: string | null;
  category: string;
  description: string;
  eligibility: string;
  benefits: string;
  application_process: string;
  target_farmer_types?: string[] | null;
  official_url?: string | null;
}

export interface KnowledgeDocument {
  id: string;
  title: string;
  source_org: string;
  category: string;
  language: string;
  summary?: string | null;
  chunk_count: number;
}

export interface NotificationItem {
  id: string;
  category: string;
  title: string;
  message: string;
  severity: "info" | "warning" | "critical";
  is_read: boolean;
  created_at: string;
}
