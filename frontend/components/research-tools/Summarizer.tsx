
'use client';

import { Sparkles } from 'lucide-react';
import PageIntro from '@/components/common/PageIntro';
import EmptyState from '@/components/common/EmptyState';
import GeneratorOutput from './GeneratorOutput';

type SummarizerProps = {
  documents: string[];
  selected: string;
  busy: boolean;
  output: string;
  onSelect: (value: string) => void;
  onGenerate: () => void;
  onNavigate: () => void;
};

export default function Summarizer({
  documents,
  selected,
  busy,
  output,
  onSelect,
  onGenerate,
  onNavigate,
}: SummarizerProps) {
  return (
    <>
      <PageIntro
        tag="DOCUMENT INTELLIGENCE"
        title="Summarize a paper"
        description="Get a focused summary from the indexed content of a selected document."
      />

      <div className="tool-panel">
        <div className="tool-header">
          <div className="tool-badge"><Sparkles size={17} /></div>
          <div>
            <b>Document summary</b>
            <p>Generated using your existing FastAPI research pipeline.</p>
          </div>
        </div>

        <div className="form-grid">
          <label>
            Document
            <select
              value={selected}
              onChange={event => onSelect(event.target.value)}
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
          disabled={busy || !selected}
          onClick={onGenerate}
        >
          {busy ? 'Generating…' : <><Sparkles size={15} /> Generate summary</>}
        </button>
      </div>

      <GeneratorOutput title="Summary" output={output} />

      {!output && !documents.length && (
        <EmptyState
          title="Add a document to begin"
          text="Upload documents first, then return here to generate grounded insights."
          action={onNavigate}
        />
      )}
    </>
  );
}
