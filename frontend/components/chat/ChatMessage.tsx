
'use client';

import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Check, Copy, Sparkles } from 'lucide-react';
import type { Citation } from '@/lib/api';
import CitationCard from './CitationCard';

type ChatMessageProps = {
  role: 'user' | 'assistant';
  text: string;
  citations?: Citation[];
};

export default function ChatMessage({
  role,
  text,
  citations = [],
}: ChatMessageProps) {
  const [copied, setCopied] = useState(false);

  async function copyAnswer() {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();

        const successful = document.execCommand('copy');
        textarea.remove();

        if (!successful) {
          throw new Error('Copy command failed');
        }
      }

      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error('Unable to copy answer:', error);
      alert('Could not copy the answer. Please try selecting the text manually.');
    }
  }

  return (
    <div className={`message ${role}`}>
      <div className="message-avatar">
        {role === 'assistant' ? <Sparkles size={14} /> : <span>SM</span>}
      </div>

      <div className="message-body">
        <div className="message-label">
          {role === 'assistant' ? 'Atlas assistant' : 'You'}
        </div>

        <div className="markdown">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {text}
          </ReactMarkdown>
        </div>

        {role === 'assistant' && <CitationCard citations={citations} />}

        <button
          className="copy-action"
          onClick={copyAnswer}
          type="button"
          aria-label="Copy answer"
        >
          {copied ? <Check size={14} /> : <Copy size={14} />}
          {copied ? 'Copied!' : 'Copy answer'}
        </button>
      </div>
    </div>
  );
}
