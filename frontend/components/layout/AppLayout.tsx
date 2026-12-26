'use client';

import { useState, type ReactNode } from 'react';
import type { AuthUser } from '@/lib/api';

import Sidebar from './Sidebar';
import Topbar from './Topbar';

import type {
  NavigationItem,
  Section,
} from './types';

type AppLayoutProps = {
  children: ReactNode;
  navigation: NavigationItem[];
  section: Section;
  documentCount: number;
  apiOnline: boolean | null;
  dark: boolean;
  mobileMenu: boolean;
  error: string;
  user: AuthUser;
  onLogout: () => void;
  onNavigate: (section: Section) => void;
  onToggleTheme: () => void;
  onOpenMenu: () => void;
  onCloseMenu: () => void;
  onDismissError: () => void;
};

export default function AppLayout({
  children,
  navigation,
  section,
  documentCount,
  apiOnline,
  dark,
  mobileMenu,
  error,
  user,
  onLogout,
  onNavigate,
  onToggleTheme,
  onOpenMenu,
  onCloseMenu,
  onDismissError,
}: AppLayoutProps) {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const handleSidebarToggle = () => {
    if (mobileMenu) {
      onCloseMenu();
    } else {
      setSidebarCollapsed(true);
    }
  };

  const handleMenuOpen = () => {
    if (sidebarCollapsed) {
      setSidebarCollapsed(false);
    } else {
      onOpenMenu();
    }
  };

  return (
    <main className={`app-shell ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
      <Sidebar
        navigation={navigation}
        activeSection={section}
        documentCount={documentCount}
        mobileMenu={mobileMenu}
        user={user}
        onLogout={onLogout}
        onNavigate={onNavigate}
        onClose={handleSidebarToggle}
      />

      {mobileMenu && (
        <button
          className="scrim"
          onClick={onCloseMenu}
          aria-label="Close menu"
        />
      )}

      <section className="main-area">
        <Topbar
          user={user}
          section={section}
          apiOnline={apiOnline}
          dark={dark}
          onToggleTheme={onToggleTheme}
          onOpenMenu={handleMenuOpen}
          onLogout={onLogout}
        />

        <div className="page-scroll">
          <div className="content">
            {error && (
              <div className="alert">
                <span>{error}</span>
                <button onClick={onDismissError} aria-label="Dismiss error">
                  ×
                </button>
              </div>
            )}
            {children}
          </div>
        </div>

        <footer className="footer">
          <span>ResearchPilot AI</span>
          <span>
            Responses and source metadata provided by your FastAPI service.
          </span>
        </footer>
      </section>
    </main>
  );
}
