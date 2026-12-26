
import { FileText } from 'lucide-react';
import type { Citation } from '@/lib/api';

type CitationCardProps = {
  citations: Citation[];
};

export default function CitationCard({ citations }: CitationCardProps) {
  if (!citations.length) return null;

  const groupedSources = Array.from(
    citations.reduce((groups, citation) => {
      const existing = groups.get(citation.source) ?? [];
      existing.push(citation);
      groups.set(citation.source, existing);
      return groups;
    }, new Map<string, Citation[]>())
  );

  return (
    <div className="sources">
      <div className="sources-title">
        Sources · {groupedSources.length}
      </div>

      {groupedSources.map(([source, sourceCitations]) => {
        const pages = Array.from(
          new Set(sourceCitations.map((citation) => citation.page))
        );

        return (
          <div className="source-card" key={source}>
            <FileText size={15} />

            <div>
              <b>{source}</b>

              <small>
                Pages: {pages.join(', ')}
                {' · '}
                {sourceCitations.length} retrieved passage
                {sourceCitations.length !== 1 ? 's' : ''}
              </small>
            </div>

            <span>{sourceCitations.length}</span>
          </div>
        );
      })}
    </div>
  );
}
