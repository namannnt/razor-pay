'use client';

import { formatINR } from '@/lib/utils';
import type { RecoveryPlan } from '@/lib/api';
import { Sparkles, CheckCircle, Play } from 'lucide-react';

interface RecoveryPanelProps {
  recoveryPlan: RecoveryPlan;
  onExecute?: () => void;
  isExecuting?: boolean;
}

export default function RecoveryPanel({ 
  recoveryPlan, 
  onExecute,
  isExecuting 
}: RecoveryPanelProps) {
  return (
    <div className="bg-gradient-to-br from-emerald-500/10 to-blue-500/10 border border-emerald-500/20 rounded-xl p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-emerald-500/20 rounded-lg">
          <Sparkles className="w-5 h-5 text-emerald-400" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-white">AI Recovery Plan</h3>
          <p className="text-sm text-slate-400">Confidence: {recoveryPlan.confidence}%</p>
        </div>
      </div>

      <div className="mb-6">
        <p className="text-white font-medium mb-3">{recoveryPlan.recommendation}</p>
        
        <div className="space-y-2">
          {recoveryPlan.steps.map((step, index) => (
            <div key={index} className="flex items-start gap-3">
              <CheckCircle className="w-4 h-4 text-emerald-400 mt-0.5 flex-shrink-0" />
              <span className="text-slate-300 text-sm">{step}</span>
            </div>
          ))}
        </div>
      </div>

      {onExecute && (
        <button
          onClick={onExecute}
          disabled={isExecuting}
          className="w-full flex items-center justify-center gap-2 bg-emerald-500 hover:bg-emerald-600 disabled:bg-emerald-500/50 text-white font-medium py-3 px-4 rounded-lg transition-colors"
        >
          {isExecuting ? (
            <>Executing...</>
          ) : (
            <>
              <Play className="w-4 h-4" />
              Execute Recovery Plan
            </>
          )}
        </button>
      )}
    </div>
  );
}
