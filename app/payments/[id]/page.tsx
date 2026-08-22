'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api, type PaymentDetail } from '@/lib/api';
import RecoveryPanel from '@/components/RecoveryPanel';
import { formatINR, formatDate, formatDateTime } from '@/lib/utils';
import toast, { Toaster } from 'react-hot-toast';
import Link from 'next/link';
import { ArrowLeft, CreditCard, Mail, AlertCircle } from 'lucide-react';

export default function PaymentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [payment, setPayment] = useState<PaymentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(false);

  useEffect(() => {
    const fetchPayment = async () => {
      try {
        const data = await api.getPaymentById(params.id as string);
        setPayment(data);
      } catch (error) {
        toast.error('Failed to load payment details');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchPayment();
  }, [params.id]);

  const handleExecuteRecovery = async () => {
    if (!payment) return;
    setExecuting(true);
    try {
      await api.runRecovery(payment.id);
      toast.success('Recovery plan executed successfully');
    } catch (error) {
      toast.error('Failed to execute recovery');
      console.error(error);
    } finally {
      setExecuting(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background p-8">
        <div className="animate-pulse space-y-6">
          <div className="h-8 bg-surface-light rounded w-48"></div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="h-96 bg-surface-light rounded-xl"></div>
            <div className="h-96 bg-surface-light rounded-xl"></div>
          </div>
        </div>
      </div>
    );
  }

  if (!payment) {
    return (
      <div className="min-h-screen bg-background p-8">
        <p className="text-slate-400">Payment not found</p>
      </div>
    );
  }

  const statusBadge = {
    success: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    failed: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    pending: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    refunded: 'bg-slate-500/10 text-slate-400 border-slate-500/20',
  };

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
      
      <div className="mb-8">
        <Link href="/payments" className="inline-flex items-center gap-2 text-slate-400 hover:text-white transition-colors mb-4">
          <ArrowLeft className="w-4 h-4" />
          Back to Payments
        </Link>
        <h1 className="text-3xl font-bold text-white">Payment Details</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Payment Info */}
        <div className="bg-surface border border-surface-light rounded-xl p-6">
          <h2 className="text-lg font-semibold text-white mb-6">Payment Information</h2>
          
          <div className="space-y-4">
            <div>
              <p className="text-slate-400 text-sm mb-1">Payment ID</p>
              <p className="text-white font-mono">{payment.id}</p>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-slate-400 text-sm mb-1">Amount</p>
                <p className="text-white font-semibold text-lg">{formatINR(payment.amount)}</p>
              </div>
              <div>
                <p className="text-slate-400 text-sm mb-1">Status</p>
                <span className={`inline-flex px-3 py-1 rounded-full text-xs font-medium border ${statusBadge[payment.status]}`}>
                  {payment.status}
                </span>
              </div>
            </div>

            <div>
              <p className="text-slate-400 text-sm mb-1">Customer</p>
              <div className="flex items-center gap-2 text-white">
                <CreditCard className="w-4 h-4 text-slate-400" />
                {payment.customerName}
              </div>
            </div>

            <div>
              <p className="text-slate-400 text-sm mb-1">Email</p>
              <div className="flex items-center gap-2 text-white">
                <Mail className="w-4 h-4 text-slate-400" />
                {payment.customerEmail}
              </div>
            </div>

            <div>
              <p className="text-slate-400 text-sm mb-1">Payment Method</p>
              <p className="text-white">{payment.paymentMethod}</p>
            </div>

            <div>
              <p className="text-slate-400 text-sm mb-1">Date</p>
              <p className="text-white">{formatDateTime(payment.date)}</p>
            </div>

            {payment.failureReason && (
              <div className="bg-rose-500/10 border border-rose-500/20 rounded-lg p-4">
                <div className="flex items-start gap-2">
                  <AlertCircle className="w-5 h-5 text-rose-400 mt-0.5" />
                  <div>
                    <p className="text-rose-400 font-medium text-sm">Failure Reason</p>
                    <p className="text-slate-300 text-sm mt-1">{payment.failureReason}</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Recovery Plan */}
        <div className="space-y-6">
          {payment.recoveryPlan ? (
            <RecoveryPanel 
              recoveryPlan={payment.recoveryPlan}
              onExecute={handleExecuteRecovery}
              isExecuting={executing}
            />
          ) : (
            <div className="bg-surface border border-surface-light rounded-xl p-6 text-center">
              <p className="text-slate-400">No AI recovery plan available for this payment.</p>
            </div>
          )}

          {/* Timeline */}
          <div className="bg-surface border border-surface-light rounded-xl p-6">
            <h2 className="text-lg font-semibold text-white mb-4">Timeline</h2>
            <div className="space-y-4">
              {payment.timeline.map((event, index) => (
                <div key={index} className="flex items-start gap-3">
                  <div className="w-2 h-2 bg-emerald-400 rounded-full mt-2"></div>
                  <div className="flex-1">
                    <p className="text-white text-sm">{event.event}</p>
                    <p className="text-slate-400 text-xs mt-1">{formatDateTime(event.timestamp)}</p>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded ${event.status === 'success' ? 'bg-emerald-500/10 text-emerald-400' : event.status === 'failed' ? 'bg-rose-500/10 text-rose-400' : 'bg-slate-500/10 text-slate-400'}`}>
                    {event.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
