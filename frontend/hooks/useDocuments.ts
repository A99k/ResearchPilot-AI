import { useCallback, useState } from 'react';
import { api } from '@/lib/api';

export function useDocuments() {
  const [documents, setDocuments] = useState<string[]>([]);
  const [selected, setSelected] = useState('');
  const [second, setSecond] = useState('');

  const refreshDocuments = useCallback(async () => {
    const files = await api.documents();

    setDocuments(files);

    setSelected(current =>
      current && files.includes(current) ? current : files[0] || ''
    );

    setSecond(current =>
      current && files.includes(current)
        ? current
        : files.find(file => file !== files[0]) || ''
    );

    return files;
  }, []);

  const deleteDocument = useCallback(async (name: string) => {
    const response = await api.remove(name);
    const remaining = response.data?.remaining_documents;

    const nextDocuments =
      Array.isArray(remaining) &&
      remaining.every(item => typeof item === 'string')
        ? remaining as string[]
        : (await api.documents());

    setDocuments(nextDocuments);

    setSelected(current =>
      current === name ? nextDocuments[0] || '' : current
    );

    setSecond(current =>
      current === name
        ? nextDocuments.find(file => file !== nextDocuments[0]) || ''
        : current
    );

    return nextDocuments;
  }, []);

  return {
    documents,
    setDocuments,
    selected,
    setSelected,
    second,
    setSecond,
    refreshDocuments,
    deleteDocument,
  };
}
