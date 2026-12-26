'use client';

import {
  ArrowRight,
  BookOpen,
  Check,
  FileText,
  GraduationCap,
  MessageSquareText,
  Scale,
  Search,
  Sparkles,
} from 'lucide-react';

import type { Section } from '@/components/layout/types';
import DocumentList from '@/components/common/DocumentList';
import EmptyState from '@/components/common/EmptyState';

type OverviewProps = {
  documents: string[];
  onNavigate: (section: Section) => void;
};

const tools: [Section, string, string][] = [
  ['Research chat', 'Ask your library', 'Get cited answers grounded in your documents.'],
  ['Semantic search', 'Find a passage', 'Search by meaning across your indexed research.'],
  ['Summarize', 'Create a summary', 'Surface the core argument and key findings.'],
  ['Compare', 'Compare papers', 'Understand where two studies align or diverge.'],
  ['Study notes', 'Build study notes', 'Turn a paper into a focused learning guide.'],
];

export default function Overview({ documents, onNavigate }: OverviewProps) {
  return (
    <>
      <div className="welcome">
        <div>
          <div className="eyebrow"><i /> YOUR AI RESEARCH WORKSPACE</div>
          <h1>Good research starts<br />with a better question.</h1>
          <p>
            Bring your papers together. Find the signal, follow the sources,
            and move your thinking forward.
          </p>
          <button
            className="button primary"
            onClick={() => onNavigate('Research chat')}
          >
            <Sparkles size={16} /> Ask your documents <ArrowRight size={15} />
          </button>
        </div>

        <div className="hero-art" aria-hidden="true">
          <div className="orb" />
          <div className="hero-core"><Sparkles size={24} /></div>
          <div className="float-card fa"><FileText size={15} /> Research paper</div>
          <div className="float-card fb">
            <MessageSquareText size={15} /> Grounded answer <Check size={13} />
          </div>
          <div className="float-card fc"><BookOpen size={15} /> Source passages</div>
        </div>
      </div>

      <div className="section-heading">
        <div>
          <h2>Research tools</h2>
          <p>Move from source material to useful insight.</p>
        </div>
        <span className="muted-label">YOUR WORKFLOW</span>
      </div>

      <div className="action-grid">
        {tools.map(([destination, title, description], index) => (
          <button
            className="action-card"
            key={destination}
            onClick={() => onNavigate(destination)}
          >
            <div className={`action-icon a${index}`}>
              {index === 0 ? <MessageSquareText size={19} />
                : index === 1 ? <Search size={19} />
                : index === 2 ? <FileText size={19} />
                : index === 3 ? <Scale size={19} />
                : <GraduationCap size={19} />}
            </div>
            <div className="action-title">
              {title}<ArrowRight size={14} />
            </div>
            <p>{description}</p>
          </button>
        ))}
      </div>

      <div className="section-heading library-heading">
        <div>
          <h2>Your library</h2>
          <p>Documents available to your research assistant.</p>
        </div>
        <button className="text-button" onClick={() => onNavigate('Documents')}>
          View library <ArrowRight size={14} />
        </button>
      </div>

      {documents.length ? (
        <DocumentList documents={documents.slice(0, 4)} />
      ) : (
        <EmptyState
          title="Your library is ready to grow"
          text="Upload a paper or image to start asking questions."
          action={() => onNavigate('Documents')}
        />
      )}
    </>
  );
}
