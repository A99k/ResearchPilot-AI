'use client';

import { Activity, FileImage, FileText, Trash2 } from 'lucide-react';
import EmptyState from '@/components/common/EmptyState';

type DocumentsListProps = {
  documents: string[];
  busy: boolean;
  onRefresh: () => void;
  onDelete: (name: string) => void;
  onUploadClick: () => void;
};

export default function DocumentsList({
  documents,
  busy,
  onRefresh,
  onDelete,
  onUploadClick,
}: DocumentsListProps) {
  return (
    <>
      <div className="section-heading library-heading">
        <div>
          <h2>Indexed documents</h2>
          <p>
            {documents.length} {documents.length === 1 ? 'document' : 'documents'} in your library
          </p>
        </div>

        <button
          className="icon-button"
          onClick={onRefresh}
          aria-label="Refresh documents"
        >
          <Activity size={16} />
        </button>
      </div>

      {documents.length ? (
        <div className="doc-table">
          {documents.map(name => (
            <div className="doc-row" key={name}>
              <div className="file-icon">
                {/\.(png|jpe?g|bmp|tiff)$/i.test(name)
                  ? <FileImage size={17} />
                  : <FileText size={17} />}
              </div>

              <div className="doc-meta">
                <b>{name}</b>
                <small>Available for research</small>
              </div>

              <span className="badge"><i /> Indexed</span>

              <button
                className="icon-button"
                aria-label={`Delete ${name} from the library and backend storage`}
                title="Delete uploaded file and indexed data"
                disabled={busy}
                onClick={() => onDelete(name)}
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
      ) : (
        <EmptyState
          title="No documents yet"
          text="Upload your first PDF or image to start a grounded research session."
          action={onUploadClick}
        />
      )}
    </>
  );
}
