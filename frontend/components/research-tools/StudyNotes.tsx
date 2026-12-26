
'use client';

import { Sparkles } from 'lucide-react';
import PageIntro from '@/components/common/PageIntro';
import EmptyState from '@/components/common/EmptyState';
import GeneratorOutput from './GeneratorOutput';

const noteTypes = [
  'detailed',
  'short',
  'flashcards',
  'interview',
  'mcq',
  'revision',
  'cheatsheet',
  'mindmap',
  'faq',
  'exam',
];

type StudyNotesProps = {
  documents: string[];
  selected: string;
  noteType: string;
  busy: boolean;
  output: string;
  onSelect: (value: string) => void;
  onNoteTypeChange: (value: string) => void;
  onGenerate: () => void;
  onNavigate: () => void;
};

export default function StudyNotes({
  documents,
  selected,
  noteType,
  busy,
  output,
  onSelect,
  onNoteTypeChange,
  onGenerate,
  onNavigate,
}: StudyNotesProps) {
  return (
    <>
      <PageIntro
        tag="LEARNING STUDIO"
        title="Study notes"
        description="Create a structured learning aid from one of your documents."
      />

      <div className="tool-panel">
        <div className="tool-header">
          <div className="tool-badge"><Sparkles size={17} /></div>
          <div>
            <b>Study guide</b>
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

          <label>
            Note format
            <select
              value={noteType}
              onChange={event => onNoteTypeChange(event.target.value)}
            >
              {noteTypes.map(type => (
                <option key={type} value={type}>
                  {type[0].toUpperCase() + type.slice(1)}
                </option>
              ))}
            </select>
          </label>
        </div>

        <button
          className="button primary"
          disabled={busy || !selected}
          onClick={onGenerate}
        >
          {busy ? 'Generating…' : <><Sparkles size={15} /> Generate notes</>}
        </button>
      </div>

      <GeneratorOutput title="Study notes" output={output} />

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
