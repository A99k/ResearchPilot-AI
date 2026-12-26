import { useState } from 'react';
import { api, type SearchResponse } from '@/lib/api';

type Run = <T>(
  operation: () => Promise<T>,
  done: (value: T) => void
) => void;

export function useSemanticSearch(run: Run) {
  const [results, setResults] = useState<SearchResponse['documents']>([]);

  function searchDocuments(query: string) {
    const trimmed = query.trim();

    if (!trimmed) return;

    void run(() => api.search(trimmed), response => {
      setResults(
        (response as { response?: SearchResponse }).response?.documents || []
      );
    });
  }

  function clearResults() {
    setResults([]);
  }

  return {
    results,
    searchDocuments,
    clearResults,
  };
}
