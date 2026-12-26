'use client';

import type { RefObject } from 'react';
import { Plus, Upload } from 'lucide-react';

type DocumentUploadProps = {
  busy: boolean;
  dragging: boolean;
  inputRef: RefObject<HTMLInputElement | null>;
  onFilesSelected: (files: FileList | null) => void;
  onDraggingChange: (dragging: boolean) => void;
};

export default function DocumentUpload({
  busy,
  dragging,
  inputRef,
  onFilesSelected,
  onDraggingChange,
}: DocumentUploadProps) {
  return (
    <div
      className={`dropzone ${dragging ? 'dragging' : ''}`}
      onDragOver={event => {
        event.preventDefault();
        onDraggingChange(true);
      }}
      onDragLeave={() => onDraggingChange(false)}
      onDrop={event => {
        event.preventDefault();
        onDraggingChange(false);
        onFilesSelected(event.dataTransfer.files);
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.png,.jpg,.jpeg,.bmp,.tiff"
        multiple
        hidden
        onChange={event => onFilesSelected(event.target.files)}
      />

      <div className="upload-symbol"><Upload size={21} /></div>
      <h3>{busy ? 'Processing your documents' : 'Drop documents here'}</h3>
      <p>PDFs and images — indexed for chat, search and study tools.</p>

      <button
        className="button primary"
        disabled={busy}
        onClick={() => inputRef.current?.click()}
      >
        <Plus size={15} />
        {busy ? 'Working…' : 'Choose files'}
      </button>

      <small>Multiple files supported · PDF, PNG, JPG, BMP, TIFF</small>
    </div>
  );
}
