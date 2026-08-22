'use client';

import { Sparkles, Copy, Check } from 'lucide-react';
import { useState } from 'react';

interface DisputeEvidencePanelProps {
  disputeId: string;
  initialEvidence?: string;
  onGenerate?: () => Promise<string>;
}

export default function DisputeEvidencePanel({ 
  disputeId, 
  initialEvidence,
  onGenerate 
}: DisputeEvidencePanelProps) {
  const [evidence, setEvidence] = useState(initialEvidence || '');
  const [isGenerating, setIsGenerating] = useState(!initialEvidence);
  const [copied, setCopied] = useState(false);

  const handleGenerate = async () => {
    if (!onGenerate) return;
    setIsGenerating(true);
    try {
      const generated = await onGenerate();
      setEvidence(generated);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(evidence);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (!evidence && !isGenerating) {
    return (
      <div className="bg-surface border border-surface-light rounded-xl p-6">
        <div className="text-center py-8">
          <Sparkles className="w-12 h-12 text-slate-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-white mb-2">AI Evidence Generator</h3>
          <p className="text-slate-400 mb-4">Generate compelling evidence to win this dispute</p>
          {onGenerate && (
            <button
              onClick={handleGenerate}
              className="bg-emerald-500 hover:bg-emerald-600 text-white font-medium py-2 px-6 rounded-lg transition-colors"
            >
              Generate Evidence
            </button>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-surface border border-surface-light rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-emerald-500/20 rounded-lg">
            <Sparkles className="w-5 h-5 text-emerald-400" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-white">AI-Generated Evidence</h3>
            <p className="text-sm text-slate-400">Dispute ID: {disputeId.slice(0, 8)}...</p>
          </div>
        </div>
        {evidence && (
          <button
            onClick={handleCopy}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition-colors"
          >
            {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
            {copied ? 'Copied' : 'Copy'}
          </button>
        )}
      </div>

      {isGenerating ? (
        <div className="animate-pulse space-y-3">
          <div className="h-4 bg-surface-light rounded w-full"></div>
          <div className="h-4 bg-surface-light rounded w-5/6"></div>
          <div className="h-4 bg-surface-light rounded w-4/5"></div>
          <div className="h-4 bg-surface-light rounded w-3/4"></div>
        </div>
      ) : (
        <div className="bg-surface-light rounded-lg p-4">
          <pre className="text-sm text-slate-300 whitespace-pre-wrap font-sans">{evidence}</pre>
        </div>
      )}
    </div>
  );
}
