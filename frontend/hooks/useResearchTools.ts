import { useState } from 'react';
import { api } from '@/lib/api';
import type { Section } from '@/components/layout/types';

type Run = <T>(
  operation: () => Promise<T>,
  done: (value: T) => void
) => void;

function outputText(value: unknown): string {
  if (typeof value === 'string') return value;
  if (!value || typeof value !== 'object') return String(value ?? '');

  return Object.entries(value as Record<string, unknown>)
    .map(([key, item]) =>
      `## ${key.replaceAll('_', ' ')}\n\n${
        typeof item === 'string'
          ? item
          : JSON.stringify(item, null, 2)
      }`
    )
    .join('\n\n');
}

export function useResearchTools(run: Run) {
  const [output, setOutput] = useState('');

  function generate(
    section: Section,
    selected: string,
    second: string,
    noteType: string
  ) {
    if (!selected) return;

    const operation =
      section === 'Summarize'
        ? () => api.summarize(selected)
        : section === 'Compare'
          ? () => api.compare(selected, second)
          : () => api.notes(selected, noteType);

    void run(operation, response => {
      setOutput(
        outputText(
          (response as { response?: unknown }).response
        )
      );
    });
  }

  return {
    output,
    generate,
  };
}
