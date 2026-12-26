'use client';

import type { RefObject } from 'react';
import { ArrowRight, Plus, Sparkles } from 'lucide-react';
import type { Citation } from '@/lib/api';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import Loading from '@/components/common/Loading';

export type Message = {
  role: 'user' | 'assistant';
  text: string;
  citations?: Citation[];
};

type ResearchChatProps = {
  messages: Message[];
  documents: string[];
  busy: boolean;
  query: string;
  feedRef: RefObject<HTMLDivElement | null>;
  onQueryChange: (value: string) => void;
  onSend: () => void;
  onNewConversation: () => void;
};

const prompts = [
  'What are the main findings?',
  'Compare the key approaches',
  'What limitations are discussed?',
];

export default function ResearchChat({
  messages,
  documents,
  busy,
  query,
  feedRef,
  onQueryChange,
  onSend,
  onNewConversation,
}: ResearchChatProps) {
  return (
    <>
      <div className="chat-top">
        <div>
          <div className="eyebrow">
            <i /> GROUNDED IN YOUR LIBRARY
          </div>
          <h1>Research assistant</h1>
          <p>Ask a question and explore the sources behind each answer.</p>
        </div>

        <button
          className="button secondary small"
          onClick={onNewConversation}
        >
          <Plus size={15} /> New conversation
        </button>
      </div>

      <div className="chat-panel">
        <div className="chat-feed" ref={feedRef}>
          {!messages.length ? (
            <div className="chat-welcome">
              <div className="chat-spark">
                <Sparkles size={22} />
              </div>

              <h2>What are you researching?</h2>

              <p>
                Ask across {documents.length} indexed{' '}
                {documents.length === 1 ? 'document' : 'documents'}.
                Responses include citations returned by your research API.
              </p>

              <div className="prompt-chips">
                {prompts.map(prompt => (
                  <button
                    key={prompt}
                    onClick={() => onQueryChange(prompt)}
                  >
                    {prompt}
                    <ArrowRight size={13} />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <ChatMessage
                key={index}
                role={message.role}
                text={message.text}
                citations={message.citations}
              />
            ))
          )}

          {busy && (
            <Loading message="Searching your research library…" />
          )}
        </div>

        <ChatInput
          query={query}
          busy={busy}
          onQueryChange={onQueryChange}
          onSend={onSend}
        />
      </div>
    </>
  );
}
