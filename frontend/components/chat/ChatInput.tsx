'use client';

import { Send } from 'lucide-react';

type ChatInputProps = {
  query: string;
  busy: boolean;
  onQueryChange: (value: string) => void;
  onSend: () => void;
};

export default function ChatInput({
  query,
  busy,
  onQueryChange,
  onSend,
}: ChatInputProps) {
  return (
    <div className="composer">
      <textarea
        value={query}
        onChange={event => onQueryChange(event.target.value)}
        onKeyDown={event => {
          if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            onSend();
          }
        }}
        placeholder="Ask anything about your documents…"
        rows={2}
      />

      <div className="composer-bottom">
        <span>Enter to send · Shift + Enter for new line</span>

        <button
          className="send-button"
          disabled={!query.trim() || busy}
          onClick={onSend}
          aria-label="Send question"
        >
          <Send size={16} />
        </button>
      </div>
    </div>
  );
}
