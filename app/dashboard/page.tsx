'use client';

import { useEffect, useState } from 'react';
import { api, type DashboardStats, type RevenueTrend, type PaymentStatusDist } from '@/lib/api';
import StatCard from '@/components/StatCard';
import { DollarSign, AlertCircle, CheckCircle, MessageSquare, Zap } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { formatINR } from '@/lib/utils';
import toast, { Toaster } from 'react-hot-toast';

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [revenueTrend, setRevenueTrend] = useState<RevenueTrend[]>([]);
  const [statusDist, setStatusDist] = useState<PaymentStatusDist[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsData, trendData, distData] = await Promise.all([
          api.getDashboardStats(),
          api.getRevenueTrend(),
          api.getPaymentStatusDistribution(),
        ]);
        setStats(statsData);
        setRevenueTrend(trendData);
        setStatusDist(distData);
      } catch (error) {
        toast.error('Failed to load dashboard data');
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const COLORS = ['#10b981', '#ef4444', '#f59e0b', '#64748b'];

  if (loading) {
    return (
      <div className="min-h-screen bg-background p-8">
        <div className="animate-pulse space-y-8">
          <div className="h-8 bg-surface-light rounded w-48"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-32 bg-surface-light rounded-xl"></div>
            ))}
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="h-80 bg-surface-light rounded-xl"></div>
            <div className="h-80 bg-surface-light rounded-xl"></div>
          </div>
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
      
      <h1 className="text-3xl font-bold text-white mb-8">Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
        <StatCard
          title="At-Risk Revenue"
          value={stats?.atRiskRevenue || 0}
          icon={<DollarSign className="w-6 h-6" />}
          color="rose"
          trend="down"
          trendValue="12%"
        />
        <StatCard
          title="Failed Payments"
          value={stats?.failedPayments || 0}
          icon={<AlertCircle className="w-6 h-6" />}
          color="amber"
          trend="down"
          trendValue="5%"
        />
        <StatCard
          title="Recovered Today"
          value={stats?.recoveredToday || 0}
          icon={<CheckCircle className="w-6 h-6" />}
          color="emerald"
          trend="up"
          trendValue="23%"
        />
        <StatCard
          title="Open Disputes"
          value={stats?.openDisputes || 0}
          icon={<MessageSquare className="w-6 h-6" />}
          color="blue"
        />
        <StatCard
          title="Actions Today"
          value={stats?.actionsToday || 0}
          icon={<Zap className="w-6 h-6" />}
          color="emerald"
          trend="up"
          trendValue="8%"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Revenue Trend Chart */}
        <div className="bg-surface border border-surface-light rounded-xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Revenue Trend (7 Days)</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={revenueTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} tickFormatter={(value) => `₹${value/1000}k`} />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                formatter={(value: number) => [formatINR(value), 'Revenue']}
              />
              <Line type="monotone" dataKey="revenue" stroke="#10b981" strokeWidth={2} dot={{ fill: '#10b981' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Payment Status Distribution */}
        <div className="bg-surface border border-surface-light rounded-xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Payment Status Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={statusDist}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="count"
              >
                {statusDist.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
