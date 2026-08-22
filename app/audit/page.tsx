'use client';

import { useEffect, useState } from 'react';
import { api, type AuditLog } from '@/lib/api';
import AuditLogTable from '@/components/AuditLogTable';
import toast, { Toaster } from 'react-hot-toast';
import Link from 'next/link';
import { FileText } from 'lucide-react';

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const data = await api.getAuditLogs();
        setLogs(data);
      } catch (error) {
        toast.error('Failed to load audit logs');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchLogs();
  }, []);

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
          <h1 className="text-3xl font-bold text-white mb-2">Audit Log</h1>
          <p className="text-slate-400">Track all system actions and changes</p>
        </div>
        <Link href="/dashboard" className="text-slate-400 hover:text-white transition-colors">
          ← Back to Dashboard
        </Link>
      </div>

      <AuditLogTable logs={logs} />
    </div>
  );
}
