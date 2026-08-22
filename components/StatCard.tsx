import { formatINR } from '@/lib/utils';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  trend?: 'up' | 'down' | 'neutral';
  trendValue?: string;
  color?: 'emerald' | 'rose' | 'amber' | 'blue';
}

export default function StatCard({ 
  title, 
  value, 
  icon, 
  trend, 
  trendValue,
  color = 'blue' 
}: StatCardProps) {
  const colorClasses = {
    emerald: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    rose: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
    amber: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    blue: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
  };

  const trendIcon = {
    up: <TrendingUp className="w-4 h-4 text-emerald-400" />,
    down: <TrendingDown className="w-4 h-4 text-rose-400" />,
    neutral: <Minus className="w-4 h-4 text-slate-400" />,
  };

  return (
    <div className="bg-surface border border-surface-light rounded-xl p-6 hover:border-slate-700 transition-colors">
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
        {trend && trendValue && (
          <div className="flex items-center gap-1 text-sm">
            {trendIcon[trend]}
            <span className={trend === 'up' ? 'text-emerald-400' : trend === 'down' ? 'text-rose-400' : 'text-slate-400'}>
              {trendValue}
            </span>
          </div>
        )}
      </div>
      <h3 className="text-slate-400 text-sm font-medium mb-2">{title}</h3>
      <p className="text-2xl font-bold text-white">
        {typeof value === 'number' ? formatINR(value) : value}
      </p>
    </div>
  );
}
