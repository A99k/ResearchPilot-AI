
'use client';

import { ArrowRight, Search } from 'lucide-react';

type SearchBarProps = {
  query: string;
  busy: boolean;
  onQueryChange: (value: string) => void;
  onSearch: () => void;
};

export default function SearchBar({
  query,
  busy,
  onQueryChange,
  onSearch,
}: SearchBarProps) {
  return (
    <div className="search-bar">
      <Search size={18} />

      <input
        value={query}
        onChange={(event) => onQueryChange(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter') onSearch();
        }}
        placeholder="Describe what you’re looking for…"
      />

      <button
        className="button primary"
        disabled={busy || !query.trim()}
        onClick={onSearch}
      >
        Search <ArrowRight size={14} />
      </button>
    </div>
  );
}
