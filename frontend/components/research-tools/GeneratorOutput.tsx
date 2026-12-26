
'use client';

import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Copy } from 'lucide-react';

type GeneratorOutputProps = {
  title: string;
  output: string;
};

export default function GeneratorOutput({
  title,
  output,
}: GeneratorOutputProps) {
  if (!output) return null;

  return (
    <article className="output-card">
      <div className="output-heading">
        <h2>{title}</h2>
        <button
          className="button secondary small"
          type="button"
          onClick={() => void navigator.clipboard.writeText(output)}
        >
          <Copy size={14} /> Copy
        </button>
      </div>

      <div className="markdown">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {output}
        </ReactMarkdown>
      </div>
    </article>
  );
}
