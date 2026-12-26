import { useState } from 'react';
import { api, type ChatResult, type Citation } from '@/lib/api';

export type Message = {
  role: 'user' | 'assistant';
  text: string;
  citations?: Citation[];
};

function normalizeAnswer(value: unknown): string {
  if (typeof value === 'string') {
    return value;
  }

  if (Array.isArray(value)) {
    return value
      .filter(
        (item): item is { type: string; text: string } =>
          typeof item === 'object' &&
          item !== null &&
          'type' in item &&
          'text' in item &&
          typeof item.type === 'string' &&
          typeof item.text === 'string'
      )
      .filter(item => item.type === 'text')
      .map(item => item.text)
      .join('\n');
  }

  if (value && typeof value === 'object') {
    const result = value as Record<string, unknown>;
    return normalizeAnswer(result.answer ?? result.text ?? '');
  }

  return '';
}

type Run = <T>(
  operation: () => Promise<T>,
  done: (value: T) => void
) => void;

export function useResearchChat(run: Run) {
  const [messages, setMessages] = useState<Message[]>([]);

  function askQuestion(question: string, busy: boolean) {
    const trimmed = question.trim();

    if (!trimmed || busy) return;

    setMessages(current => [
      ...current,
      { role: 'user', text: trimmed },
    ]);

    void run(() => api.ask(trimmed), result => {
      const response = (
        result as { response?: ChatResult }
      ).response;

      setMessages(current => [
        ...current,
        {
          role: 'assistant',
          text: normalizeAnswer(response?.answer) ||
            'The service returned an empty answer.',
          citations: response?.citations || [],
        },
      ]);
    });
  }

  function clearConversation() {
    setMessages([]);
  }

  return {
    messages,
    setMessages,
    askQuestion,
    clearConversation,
  };
}
