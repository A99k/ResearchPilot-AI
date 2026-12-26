
import { FileText } from 'lucide-react';

type SearchResultProps = {
  content: string;
  metadata: Record<string, unknown>;
};

export default function SearchResult({
  content,
  metadata,
}: SearchResultProps) {
  return (
    <article className="result-card">
      <div className="result-source">
        <FileText size={15} />
        <b>{String(metadata.source || 'Source')}</b>

        {metadata.page != null && (
          <span>Page {String(metadata.page)}</span>
        )}
      </div>

      <p>{content}</p>

      {metadata.chunk_index != null && (
        <small>Passage {String(metadata.chunk_index)}</small>
      )}
    </article>
  );
}
