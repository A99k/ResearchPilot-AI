'use client';

import AppLayout from '@/components/layout/AppLayout';
import type {
  Section,
  NavigationItem,
} from '@/components/layout/types';

import { useAppPreferences } from '@/hooks/useAppPreferences';
import { useSemanticSearch } from '@/hooks/useSemanticSearch';
import { useResearchTools } from '@/hooks/useResearchTools';
import { useResearchChat } from '@/hooks/useResearchChat';
import { useDocuments } from '@/hooks/useDocuments';
import Summarizer from '@/components/research-tools/Summarizer';
import PaperComparison from '@/components/research-tools/PaperComparison';
import StudyNotes from '@/components/research-tools/StudyNotes';
import SemanticSearch from '@/components/search/SemanticSearch';
import ResearchChat from '@/components/chat/ResearchChat';
import DocumentUpload from '@/components/documents/DocumentUpload';
import DocumentsList from '@/components/documents/DocumentsList';
import Overview from '@/components/overview/Overview';
import PageIntro from '@/components/common/PageIntro';


import { useEffect, useRef, useState } from 'react';
import {
  FileText, Files, GraduationCap, LayoutDashboard,
  MessageSquareText, Search, Scale,
} from 'lucide-react';
import { api } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';
import { useRouter } from 'next/navigation';




const navigation: NavigationItem[] = [
  { name: 'Overview', icon: LayoutDashboard, group: 'Workspace' },
  { name: 'Documents', icon: Files, group: 'Workspace' },
  { name: 'Research chat', icon: MessageSquareText, group: 'Research' },
  { name: 'Semantic search', icon: Search, group: 'Research' },
  { name: 'Summarize', icon: FileText, group: 'Create' },
  { name: 'Compare', icon: Scale, group: 'Create' },
  { name: 'Study notes', icon: GraduationCap, group: 'Create' },
];





export default function Home() {
  const router = useRouter();
  const { user, loading: authLoading, logout } = useAuth();

  useEffect(() => {
    if (!authLoading && !user) {
      router.replace('/login');
    }
  }, [authLoading, user, router]);

  const [section, setSection] = useState<Section>('Overview');
  const {
    documents,
    selected,
    setSelected,
    second,
    setSecond,
    refreshDocuments,
    deleteDocument,
  } = useDocuments();

  const {
    messages,
    askQuestion,
    clearConversation,
  } = useResearchChat(run);
  const {
    results,
    searchDocuments,
  } = useSemanticSearch(run);

  const {
    apiOnline,
    dark,
    setDark,
    mobileMenu,
    setMobileMenu,
  } = useAppPreferences();

  const [query, setQuery] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [noteType, setNoteType] = useState('detailed');
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const feed = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!user) return;

    void refreshDocuments().catch(reason => {
      setError(
        reason instanceof Error
          ? reason.message
          : 'Unable to load indexed documents.'
      );
    });
  }, [user, refreshDocuments]);


  useEffect(() => {
    feed.current?.scrollTo({ top: feed.current.scrollHeight, behavior: 'smooth' });
  }, [messages, busy]);

  async function run<T>(
    operation: () => Promise<T>,
    done: (value: T) => void
  ) {
    setBusy(true);
    setError('');

    try {
      done(await operation());
    } catch (reason) {
      setError(
        reason instanceof Error
          ? reason.message
          : 'Unable to complete the request. Please try again.'
      );
    } finally {
      setBusy(false);
    }
  }


  const { output, generate: generateResearch } =
    useResearchTools(run);

  async function uploadFiles(fileList: FileList | null) {
    if (!fileList?.length) return;
    const files = Array.from(fileList);
    const supported = /\.(pdf|png|jpe?g|bmp|tiff)$/i;
    if (files.some(file => !supported.test(file.name))) {
      setError('Choose PDF, PNG, JPG, JPEG, BMP, or TIFF files.');
      return;
    }
    setBusy(true);
    setError('');
    try { await api.upload(files); await refreshDocuments(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Upload failed.'); }
    finally { setBusy(false); if (fileInput.current) fileInput.current.value = ''; }
  }

  function generate() {
    generateResearch(section, selected, second, noteType);
  }




  function renderDocuments() {
    return (
      <>
        <PageIntro
          tag="KNOWLEDGE BASE"
          title="Your documents"
          description="Bring the research you trust into one searchable workspace."
        />

        <DocumentUpload
          busy={busy}
          dragging={dragging}
          inputRef={fileInput}
          onFilesSelected={files => void uploadFiles(files)}
          onDraggingChange={setDragging}
        />

        <DocumentsList
          documents={documents}
          busy={busy}
          onRefresh={() => {
            void refreshDocuments().catch(reason =>
              setError(
                reason instanceof Error
                  ? reason.message
                  : 'Unable to refresh documents.'
              )
            );
          }}
          onUploadClick={() => fileInput.current?.click()}
          onDelete={name => {
            if (!window.confirm(
              `Delete ${name} from the library and permanently remove its uploaded file from backend storage?`
            )) return;

            void run(() => deleteDocument(name), () => { });

          }}
        />
      </>
    );
  }

  function handleAskQuestion() {
    if (!query.trim() || busy) return;

    askQuestion(query, busy);
    setQuery('');
  }





  const content =
    section === 'Overview' ? (
      <Overview documents={documents} onNavigate={setSection} />
    ) : section === 'Documents' ? (
      renderDocuments()
    ) : section === 'Research chat' ? (
      <ResearchChat
        messages={messages}
        documents={documents}
        busy={busy}
        query={query}
        feedRef={feed}
        onQueryChange={setQuery}
        onSend={handleAskQuestion}
        onNewConversation={clearConversation}
      />
    ) : section === 'Semantic search' ? (
      <SemanticSearch
        query={query}
        results={results}
        busy={busy}
        onQueryChange={setQuery}
        onSearch={() => searchDocuments(query)}
      />
    ) : section === 'Summarize' ? (
      <Summarizer
        documents={documents}
        selected={selected}
        busy={busy}
        output={output}
        onSelect={setSelected}
        onGenerate={generate}
        onNavigate={() => setSection('Documents')}
      />
    ) : section === 'Compare' ? (
      <PaperComparison
        documents={documents}
        selected={selected}
        second={second}
        busy={busy}
        output={output}
        onSelectFirst={setSelected}
        onSelectSecond={setSecond}
        onGenerate={generate}
        onNavigate={() => setSection('Documents')}
      />
    ) : (
      <StudyNotes
        documents={documents}
        selected={selected}
        noteType={noteType}
        busy={busy}
        output={output}
        onSelect={setSelected}
        onNoteTypeChange={setNoteType}
        onGenerate={generate}
        onNavigate={() => setSection('Documents')}
      />
    );
  if (authLoading || !user) {
    return (
      <main className="auth-page">
        Checking authentication...
      </main>
    );
  }

  return (
    <AppLayout
      navigation={navigation}
      section={section}
      documentCount={documents.length}
      user={user}
      onLogout={async () => {
        try {
          await logout();
          router.replace('/login');
        } catch (reason) {
          setError(
            reason instanceof Error
              ? reason.message
              : 'Unable to log out. Please try again.'
          );
        }
      }}
      apiOnline={apiOnline}
      dark={dark}
      mobileMenu={mobileMenu}
      error={error}
      onNavigate={(nextSection) => {
        setSection(nextSection);
        setMobileMenu(false);
        setError('');
      }}
      onToggleTheme={() => setDark(value => !value)}
      onOpenMenu={() => setMobileMenu(true)}
      onCloseMenu={() => setMobileMenu(false)}
      onDismissError={() => setError('')}
    >
      {content}
    </AppLayout>
  );

}
