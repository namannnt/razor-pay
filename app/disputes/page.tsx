'use client';

import { useEffect, useState } from 'react';
import { api, type Dispute } from '@/lib/api';
import DisputeEvidencePanel from '@/components/DisputeEvidencePanel';
import { formatINR, formatDate } from '@/lib/utils';
import toast, { Toaster } from 'react-hot-toast';
import Link from 'next/link';
import { Shield, TrendingUp } from 'lucide-react';

export default function DisputesPage() {
  const [disputes, setDisputes] = useState<Dispute[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDispute, setSelectedDispute] = useState<Dispute | null>(null);

  useEffect(() => {
    const fetchDisputes = async () => {
      try {
        const data = await api.getDisputes();
        setDisputes(data);
      } catch (error) {
        toast.error('Failed to load disputes');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchDisputes();
  }, []);

  const handleGenerateEvidence = async (id: string): Promise<string> => {
    try {
      const result = await api.generateEvidence(id);
      toast.success('Evidence generated successfully');
      return result.evidence;
    } catch (error) {
      toast.error('Failed to generate evidence');
      console.error(error);
      throw error;
    }
  };

  const statusBadge = {
    open: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    won: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    lost: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    pending: 'bg-slate-500/10 text-slate-400 border-slate-500/20',
  };

  const getWinProbabilityColor = (probability: number) => {
    if (probability >= 70) return 'bg-emerald-500';
    if (probability >= 50) return 'bg-amber-500';
    return 'bg-rose-500';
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
          <h1 className="text-3xl font-bold text-white mb-2">Disputes</h1>
          <p className="text-slate-400">Manage chargebacks and generate AI evidence</p>
        </div>
        <Link href="/dashboard" className="text-slate-400 hover:text-white transition-colors">
          ← Back to Dashboard
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Disputes List */}
        <div className="lg:col-span-2">
          <div className="bg-surface border border-surface-light rounded-xl overflow-hidden">
            <table className="w-full">
              <thead className="bg-surface-light">
                <tr>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Dispute ID</th>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Customer</th>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Amount</th>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Reason</th>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Status</th>
                  <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Win Probability</th>
                  <th className="text-right text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-light">
                {disputes.map((dispute) => (
                  <tr 
                    key={dispute.id} 
                    className={`hover:bg-surface-light/50 transition-colors cursor-pointer ${selectedDispute?.id === dispute.id ? 'bg-surface-light' : ''}`}
                    onClick={() => setSelectedDispute(dispute)}
                  >
                    <td className="px-6 py-4 text-sm text-slate-300 font-mono">{dispute.id.slice(0, 8)}...</td>
                    <td className="px-6 py-4 text-sm text-white">{dispute.customerName}</td>
                    <td className="px-6 py-4 text-sm text-white font-medium">{formatINR(dispute.amount)}</td>
                    <td className="px-6 py-4 text-sm text-slate-300">{dispute.reason}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border ${statusBadge[dispute.status]}`}>
                        {dispute.status}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-2">
                        <div className="flex-1 h-2 bg-slate-700 rounded-full overflow-hidden max-w-[100px]">
                          <div 
                            className={`h-full ${getWinProbabilityColor(dispute.winProbability)}`}
                            style={{ width: `${dispute.winProbability}%` }}
                          ></div>
                        </div>
                        <span className="text-sm text-white">{dispute.winProbability}%</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedDispute(dispute);
                        }}
                        className="text-sm text-emerald-400 hover:text-emerald-300 transition-colors"
                      >
                        Generate Evidence
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {disputes.length === 0 && (
              <div className="p-8 text-center text-slate-400">
                No disputes found.
              </div>
            )}
          </div>
        </div>

        {/* Evidence Panel */}
        <div>
          {selectedDispute ? (
            <DisputeEvidencePanel
              disputeId={selectedDispute.id}
              initialEvidence={selectedDispute.evidence}
              onGenerate={() => handleGenerateEvidence(selectedDispute.id)}
            />
          ) : (
            <div className="bg-surface border border-surface-light rounded-xl p-6 text-center">
              <Shield className="w-12 h-12 text-slate-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-white mb-2">Select a Dispute</h3>
              <p className="text-slate-400 text-sm">Click on a dispute to view and generate AI evidence</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
