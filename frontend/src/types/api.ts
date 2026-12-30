export type HealthResponse = {
  status: string;
};

export type User = {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  phone: string;
  is_superuser: boolean;
  has_2fa: boolean;
  date_joined: string;
};

export type Merchant = {
  id: string;
  slug: string;
  legal_name: string;
  display_name: string;
  status: string;
  country: string;
  timezone: string;
  phone: string;
  email: string;
  website: string;
  role: string | null;
  created_at: string;
};

export type ProgramVersionBrief = {
  id: string;
  version: number;
  stamp_target: number;
};

export type MerchantProgram = {
  id: string;
  name: string;
  description: string;
  status: string;
  current_version: ProgramVersionBrief | null;
  created_at: string;
};

export type CustomerProgram = {
  id: string;
  name: string;
  description: string;
  merchant_name: string;
  stamp_target: number | null;
};

export type LoyaltyCard = {
  id: string;
  program: string;
  program_name: string;
  merchant_name: string;
  cycle_number: number;
  status: string;
  stamps_count: number;
  stamp_target: number | null;
  enrolled_version: string;
  created_at: string;
};

export type QRTokenResponse = {
  token: string;
  expires_at: string;
};

export type StampResult = {
  transaction_id: string;
  stamps_count: number;
  stamp_target: number;
  completed: boolean;
};

export type DashboardStats = {
  active_programs: number;
  total_cards: number;
  active_cards: number;
  completed_cards: number;
  unique_customers: number;
  stamps_today: number;
  stamps_7d: number;
  stamps_30d: number;
  stamps_30d_total: number;
  rewards_unlocked: number;
  rewards_redeemed: number;
  redemptions_30d: number;
};

export type SubscriptionPlan = {
  id: string;
  code: string;
  name: string;
  description: string;
  price: string;
  currency: string;
  billing_interval: string;
  limits: Record<string, number>;
  sort_order: number;
};

export type Subscription = {
  id: string;
  plan: SubscriptionPlan;
  status: string;
  current_period_start: string | null;
  current_period_end: string | null;
  grace_period_end: string | null;
  cancelled_at: string | null;
  created_at: string;
};

export type PaymentTransaction = {
  id: string;
  amount: string;
  currency: string;
  provider: string;
  status: string;
  payer_phone: string;
  created_at: string;
  confirmed_at: string | null;
};

export type Invoice = {
  id: string;
  invoice_number: string;
  period_start: string | null;
  period_end: string | null;
  amount: string;
  currency: string;
  tax: string;
  total: string;
  status: string;
  issued_at: string;
};

export type AppNotification = {
  id: string;
  type: string;
  title: string;
  body: string;
  data: Record<string, unknown>;
  read_at: string | null;
  created_at: string;
};

export type RewardDefinition = {
  id: string;
  program_id: string;
  program_name: string;
  name: string;
  description: string;
  reward_type: string;
  value: string | null;
  max_redemptions: number | null;
  validity_days: number | null;
  is_active: boolean;
  created_at: string;
};

export type Reward = {
  id: string;
  status: string;
  definition_name: string;
  reward_type: string;
  value: string | null;
  program_name: string;
  merchant_name: string;
  unlocked_at: string | null;
  expires_at: string | null;
  redeemed_at: string | null;
};

export type RedemptionResult = {
  redemption_id: string;
  reward_id: string;
  reward_name: string;
};

export type MerchantLocation = {
  id: string;
  name: string;
  slug: string;
  address: string;
  city: string;
  country: string;
  phone: string;
  status: string;
  is_primary: boolean;
  created_at: string;
  updated_at: string;
};

export type StaffProfile = {
  id: string;
  membership_id: string;
  email: string;
  role: string;
  can_scan: boolean;
  can_redeem: boolean;
  can_view_transactions: boolean;
  has_all_locations: boolean;
  is_active: boolean;
  location_ids: string[];
};

export type StaffMember = {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
  status: string;
  joined_at: string | null;
  profile: StaffProfile | null;
};

export type AdminMerchant = {
  id: string;
  slug: string;
  legal_name: string;
  display_name: string;
  status: string;
  country: string;
  email: string;
  owner_email: string | null;
  created_at: string;
};

export type AdminPayment = {
  id: string;
  merchant_slug: string;
  plan_name: string | null;
  amount: string;
  currency: string;
  provider: string;
  status: string;
  payer_phone: string;
  created_at: string;
  confirmed_at: string | null;
};

export type AuditLogEntry = {
  id: string;
  actor_email: string | null;
  actor_type: string;
  action: string;
  entity_type: string;
  entity_id: string | null;
  merchant_slug: string | null;
  metadata: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
};

export type PlatformStats = {
  merchants_total: number;
  merchants_active: number;
  merchants_pending: number;
  users_total: number;
  customers_total: number;
  loyalty_cards_total: number;
  stamp_transactions_total: number;
  subscriptions_by_status: Record<string, number>;
  payments_succeeded_total: string;
  unread_notifications: number;
};

export type LegalDocumentSummary = {
  id: string;
  slug: string;
  doc_type: string;
  name: string;
};

export type LegalDocumentVersion = {
  id: string;
  locale: string;
  version: string;
  title: string;
  body: string;
  effective_at: string | null;
  published_at: string | null;
};

export type LegalDocumentDetail = LegalDocumentSummary & {
  version: LegalDocumentVersion | null;
};
