import { Files, Plus } from 'lucide-react';

type EmptyStateProps = {
  title: string;
  text: string;
  action?: () => void;
};

export default function EmptyState({
  title,
  text,
  action,
}: EmptyStateProps) {
  return (
    <div className="empty-state">
      <div className="empty-icon">
        <Files size={20} />
      </div>

      <h3>{title}</h3>
      <p>{text}</p>

      {action && (
        <button
          className="button secondary small"
          onClick={action}
        >
          <Plus size={14} />
          Upload documents
        </button>
      )}
    </div>
  );
}
