import { formatDateTime } from '@/lib/utils';
import type { AuditLog } from '@/lib/api';

interface AuditLogTableProps {
  logs: AuditLog[];
}

export default function AuditLogTable({ logs }: AuditLogTableProps) {
  const actionBadge = {
    CREATE: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    UPDATE: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    DELETE: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    RECOVER: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    GENERATE: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
  };

  return (
    <div className="bg-surface border border-surface-light rounded-xl overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-surface-light">
            <tr>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Timestamp</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Action</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Entity</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">Entity ID</th>
              <th className="text-left text-xs font-medium text-slate-400 uppercase tracking-wider px-6 py-3">User</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-light">
            {logs.map((log) => (
              <tr key={log.id} className="hover:bg-surface-light/50 transition-colors">
                <td className="px-6 py-4 text-sm text-slate-300">{formatDateTime(log.timestamp)}</td>
                <td className="px-6 py-4">
                  <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border ${actionBadge[log.action as keyof typeof actionBadge] || 'bg-slate-500/10 text-slate-400 border-slate-500/20'}`}>
                    {log.action}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-white">{log.entity}</td>
                <td className="px-6 py-4 text-sm text-slate-300 font-mono">{log.entityId.slice(0, 12)}...</td>
                <td className="px-6 py-4 text-sm text-slate-300">{log.user}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {logs.length === 0 && (
        <div className="p-8 text-center text-slate-400">
          No audit logs found.
        </div>
      )}
    </div>
  );
}
