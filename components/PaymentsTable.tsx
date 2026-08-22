'use client';

import { useState } from 'react';
import { formatINR, formatDate, cn } from '@/lib/utils';
import type { Payment } from '@/lib/api';
import { Play, Filter, Search } from 'lucide-react';

interface PaymentsTableProps {
  payments: Payment[];
  onRunRecovery?: (id: string) => void;
  onViewDetails?: (id: string) => void;
}

export default function PaymentsTable({ 
  payments, 
  onRunRecovery,
  onViewDetails 
}: PaymentsTableProps) {
  const [filter, setFilter] = useState<'all' | 'failed' | 'pending' | 'success'>('all');
  const [search, setSearch] = useState('');

  const filteredPayments = payments.filter(payment => {
    const matchesFilter = filter === 'all' || payment.status === filter;
    const matchesSearch = payment.customerName.toLowerCase().includes(search.toLowerCase()) ||
                         payment.id.toLowerCase().includes(search.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  const statusBadge = {
    success: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    failed: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    pending: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    refunded: 'bg-slate-500/10 text-slate-400 border-slate-500/20',
  };

  return (
    <div className="bg-surface border border-surface-light rounded-xl overflow-hidden">
      {/* Filters */}
      <div className="p-4 border-b border-surface-light flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search by customer or ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-surface-light border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-slate-400" />
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value as typeof filter)}
            className="bg-surface-light border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-emerald-500"
          >
            <option value="all">All Status</option>
            <option value="failed">Failed</option>
            <option value="pending">Pending</option>
            <option value="success">Success</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-surface-light">
            <tr>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Payment ID</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Customer</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Amount</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Status</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Date</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Method</th>
              <th className="text-right text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-light">
            {filteredPayments.map((payment) => (
              <tr key={payment.id} className="hover:bg-surface-light/50 transition-colors">
                <td className="px-6 py-4 text-sm text-slate-300 font-mono">{payment.id.slice(0, 8)}...</td>
                <td className="px-6 py-4 text-sm text-white">{payment.customerName}</td>
                <td className="px-6 py-4 text-sm text-white font-medium">{formatINR(payment.amount)}</td>
                <td className="px-6 py-4">
                  <span className={cn('inline-flex px-2.5 py-1 rounded-full text-xs font-medium border', statusBadge[payment.status])}>
                    {payment.status}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-slate-300">{formatDate(payment.date)}</td>
                <td className="px-6 py-4 text-sm text-slate-300">{payment.paymentMethod}</td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2">
                    {onViewDetails && (
                      <button
                        onClick={() => onViewDetails(payment.id)}
                        className="text-sm text-blue-400 hover:text-blue-300 transition-colors"
                      >
                        View
                      </button>
                    )}
                    {payment.status === 'failed' && onRunRecovery && (
                      <button
                        onClick={() => onRunRecovery(payment.id)}
                        className="flex items-center gap-1 text-sm bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 px-3 py-1.5 rounded-lg transition-colors border border-emerald-500/20"
                      >
                        <Play className="w-3 h-3" />
                        Run Recovery
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {filteredPayments.length === 0 && (
        <div className="p-8 text-center text-slate-400">
          No payments found matching your criteria.
        </div>
      )}
    </div>
  );
}
