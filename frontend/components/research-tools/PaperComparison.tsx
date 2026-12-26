
'use client';

import { Sparkles } from 'lucide-react';
import PageIntro from '@/components/common/PageIntro';
import EmptyState from '@/components/common/EmptyState';
import GeneratorOutput from './GeneratorOutput';

type PaperComparisonProps = {
  documents: string[];
  selected: string;
  second: string;
  busy: boolean;
  output: string;
  onSelectFirst: (value: string) => void;
  onSelectSecond: (value: string) => void;
  onGenerate: () => void;
  onNavigate: () => void;
};

export default function PaperComparison({
  documents,
  selected,
  second,
  busy,
  output,
  onSelectFirst,
  onSelectSecond,
  onGenerate,
  onNavigate,
}: PaperComparisonProps) {
  return (
    <>
      <PageIntro
        tag="CROSS-PAPER ANALYSIS"
        title="Compare research"
        description="Explore similarities and differences across two papers."
      />

      <div className="tool-panel">
        <div className="tool-header">
          <div className="tool-badge"><Sparkles size={17} /></div>
          <div>
            <b>Paper comparison</b>
            <p>Generated using your existing FastAPI research pipeline.</p>
          </div>
        </div>

        <div className="form-grid">
          <label>
            Document A
            <select
              value={selected}
              onChange={event => onSelectFirst(event.target.value)}
            >
              <option value="">Select a document</option>
              {documents.map(name => (
                <option key={name} value={name}>{name}</option>
              ))}
            </select>
          </label>

          <label>
            Document B
            <select
              value={second}
              onChange={event => onSelectSecond(event.target.value)}
            >
              <option value="">Select a document</option>
              {documents.map(name => (
                <option key={name} value={name}>{name}</option>
              ))}
            </select>
          </label>
        </div>

        <button
          className="button primary"
          disabled={busy || !selected || !second || second === selected}
          onClick={onGenerate}
        >
          {busy ? 'Generating…' : <><Sparkles size={15} /> Compare documents</>}
        </button>
      </div>

      <GeneratorOutput title="Comparison" output={output} />

      {!output && !documents.length && (
        <EmptyState
          title="Add documents to begin"
          text="Upload research papers first, then return here to compare them."
          action={onNavigate}
        />
      )}
    </>
  );
}
