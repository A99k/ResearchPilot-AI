import { FileText } from 'lucide-react';

type DocumentListProps = {
  documents: string[];
};

export default function DocumentList({
  documents,
}: DocumentListProps) {
  return (
    <div className="doc-table">
      {documents.map((name) => (
        <div className="doc-row" key={name}>
          <div className="file-icon">
            <FileText size={17} />
          </div>

          <div className="doc-meta">
            <b>{name}</b>
            <small>Indexed in research library</small>
          </div>

          <span className="badge">
            <i /> Ready
          </span>
        </div>
      ))}
    </div>
  );
}
