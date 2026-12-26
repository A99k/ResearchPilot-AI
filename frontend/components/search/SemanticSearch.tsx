
'use client';

import PageIntro from '@/components/common/PageIntro';
import EmptyState from '@/components/common/EmptyState';
import SearchBar from './SearchBar';
import SearchResult from './SearchResult';

type SearchItem = {
  content: string;
  metadata: Record<string, unknown>;
};

type SemanticSearchProps = {
  query: string;
  results: SearchItem[];
  busy: boolean;
  onQueryChange: (value: string) => void;
  onSearch: () => void;
};

export default function SemanticSearch({
  query,
  results,
  busy,
  onQueryChange,
  onSearch,
}: SemanticSearchProps) {
  return (
    <>
      <PageIntro
        tag="RETRIEVAL"
        title="Semantic search"
        description="Search for ideas, methods, and evidence across your indexed documents."
      />

      <SearchBar
        query={query}
        busy={busy}
        onQueryChange={onQueryChange}
        onSearch={onSearch}
      />

      <div className="section-heading">
        <h2>
          Relevant passages{' '}
          {results.length > 0 && (
            <small>· {results.length} retrieved</small>
          )}
        </h2>
      </div>

      {busy ? (
        <div className="output-card">
          Searching indexed passages…
        </div>
      ) : results.length > 0 ? (
        <div className="results">
          {results.map((result, index) => (
            <SearchResult
              key={index}
              content={result.content}
              metadata={result.metadata}
            />
          ))}
        </div>
      ) : (
        <EmptyState
          title="Search your research"
          text="Use a natural-language query to retrieve relevant passages from your library."
        />
      )}
    </>
  );
}
