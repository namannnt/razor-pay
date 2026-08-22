'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api, type Payment } from '@/lib/api';
import PaymentsTable from '@/components/PaymentsTable';
import toast, { Toaster } from 'react-hot-toast';
import Link from 'next/link';

export default function PaymentsPage() {
  const router = useRouter();
  const [payments, setPayments] = useState<Payment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchPayments = async () => {
      try {
        const data = await api.getPayments();
        setPayments(data);
      } catch (error) {
        toast.error('Failed to load payments');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchPayments();
  }, []);

  const handleRunRecovery = async (id: string) => {
    try {
      await api.runRecovery(id);
      toast.success('Recovery process initiated successfully');
    } catch (error) {
      toast.error('Failed to run recovery');
      console.error(error);
    }
  };

  const handleViewDetails = (id: string) => {
    router.push(`/payments/${id}`);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background p-8">
        <div className="animate-pulse space-y-6">
          <div className="h-8 bg-surface-light rounded w-48"></div>
          <div className="h-96 bg-surface-light rounded-xl"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background p-8">
      <Toaster 
        position="top-right"
        toastOptions={{
          style: {
            background: '#1e293b',
            color: '#fff',
            border: '1px solid #334155',
          },
          success: { iconTheme: { primary: '#10b981', secondary: '#fff' } },
          error: { iconTheme: { primary: '#ef4444', secondary: '#fff' } },
        }}
      />
      
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Payments</h1>
          <p className="text-slate-400">Manage and recover failed payments</p>
        </div>
        <Link href="/dashboard" className="text-slate-400 hover:text-white transition-colors">
          ← Back to Dashboard
        </Link>
      </div>

      <PaymentsTable 
        payments={payments} 
        onRunRecovery={handleRunRecovery}
        onViewDetails={handleViewDetails}
      />
    </div>
  );
}
