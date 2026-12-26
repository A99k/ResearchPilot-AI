import type { LucideIcon } from 'lucide-react';

export type Section =
  | 'Overview'
  | 'Documents'
  | 'Research chat'
  | 'Semantic search'
  | 'Summarize'
  | 'Compare'
  | 'Study notes';

export type NavigationItem = {
  name: Section;
  icon: LucideIcon;
  group: string;
};
