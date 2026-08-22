export const API_BASE_URL = 'http://localhost:8000/api';

async function fetcher<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: 'Request failed' }));
      throw new Error(error.message || `HTTP ${response.status}`);
    }

    return response.json();
  } catch (error) {
    console.error(`API Error (${endpoint}):`, error);
    throw error;
  }
}

export const api = {
  // Dashboard
  getDashboardStats: () => fetcher<DashboardStats>('/dashboard/stats'),
  getRevenueTrend: () => fetcher<RevenueTrend[]>('/dashboard/revenue-trend'),
  getPaymentStatusDistribution: () => fetcher<PaymentStatusDist[]>('/dashboard/payment-status-dist'),
  
  // Payments
  getPayments: (params?: Record<string, string>) => {
    const queryString = params ? `?${new URLSearchParams(params).toString()}` : '';
    return fetcher<Payment[]>(`/payments${queryString}`);
  },
  getPaymentById: (id: string) => fetcher<PaymentDetail>(`/payments/${id}`),
  runRecovery: (id: string) => fetcher<{ success: boolean; message: string }>(`/payments/${id}/recover`, { method: 'POST' }),
  
  // Disputes
  getDisputes: () => fetcher<Dispute[]>('/disputes'),
  generateEvidence: (id: string) => fetcher<{ evidence: string }>(`/disputes/${id}/evidence`, { method: 'POST' }),
  
  // Audit
  getAuditLogs: () => fetcher<AuditLog[]>('/audit'),
};

// Types
export interface DashboardStats {
  atRiskRevenue: number;
  failedPayments: number;
  recoveredToday: number;
  openDisputes: number;
  actionsToday: number;
}

export interface RevenueTrend {
  date: string;
  revenue: number;
}

export interface PaymentStatusDist {
  status: string;
  count: number;
}

export interface Payment {
  id: string;
  customerName: string;
  amount: number;
  status: 'success' | 'failed' | 'pending' | 'refunded';
  date: string;
  paymentMethod: string;
}

export interface PaymentDetail extends Payment {
  customerEmail: string;
  failureReason?: string;
  recoveryPlan?: RecoveryPlan;
  timeline: TimelineEvent[];
}

export interface RecoveryPlan {
  recommendation: string;
  confidence: number;
  steps: string[];
}

export interface TimelineEvent {
  timestamp: string;
  event: string;
  status: string;
}

export interface Dispute {
  id: string;
  customerName: string;
  amount: number;
  reason: string;
  status: 'open' | 'won' | 'lost' | 'pending';
  winProbability: number;
  date: string;
  evidence?: string;
}

export interface AuditLog {
  id: string;
  action: string;
  entity: string;
  entityId: string;
  timestamp: string;
  user: string;
}
