import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = {
  title: 'ReviveAI - Payment Recovery Platform',
  description: 'AI-powered payment recovery and dispute management',
};

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b border-surface-light bg-surface/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-gradient-to-br from-emerald-400 to-blue-500 rounded-lg"></div>
              <span className="text-xl font-bold text-white">ReviveAI</span>
            </div>
            <div className="flex items-center gap-6">
              <Link href="/" className="text-emerald-400 font-medium">Dashboard</Link>
              <Link href="/payments" className="text-slate-400 hover:text-white transition-colors">Payments</Link>
              <Link href="/disputes" className="text-slate-400 hover:text-white transition-colors">Disputes</Link>
              <Link href="/audit" className="text-slate-400 hover:text-white transition-colors">Audit</Link>
            </div>
          </div>
        </div>
      </nav>
      
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-white mb-8">Dashboard</h1>
        <p className="text-slate-400 mb-4">Welcome to ReviveAI. Navigate using the links above or visit:</p>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Link href="/dashboard" className="bg-surface border border-surface-light rounded-xl p-6 hover:border-emerald-500/50 transition-colors group">
            <h3 className="text-lg font-semibold text-white mb-2 group-hover:text-emerald-400">Analytics Dashboard</h3>
            <p className="text-slate-400 text-sm">View revenue trends, payment stats, and key metrics</p>
          </Link>
          <Link href="/payments" className="bg-surface border border-surface-light rounded-xl p-6 hover:border-emerald-500/50 transition-colors group">
            <h3 className="text-lg font-semibold text-white mb-2 group-hover:text-emerald-400">Payments</h3>
            <p className="text-slate-400 text-sm">Manage payments and run AI recovery on failed transactions</p>
          </Link>
          <Link href="/disputes" className="bg-surface border border-surface-light rounded-xl p-6 hover:border-emerald-500/50 transition-colors group">
            <h3 className="text-lg font-semibold text-white mb-2 group-hover:text-emerald-400">Disputes</h3>
            <p className="text-slate-400 text-sm">Generate AI evidence and track dispute outcomes</p>
          </Link>
          <Link href="/audit" className="bg-surface border border-surface-light rounded-xl p-6 hover:border-emerald-500/50 transition-colors group">
            <h3 className="text-lg font-semibold text-white mb-2 group-hover:text-emerald-400">Audit Log</h3>
            <p className="text-slate-400 text-sm">View all system actions and changes</p>
          </Link>
        </div>
      </main>
    </div>
  );
}
