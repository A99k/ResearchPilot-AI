'use client';

import { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import {
  Menu,
  Moon,
  Sun,
  UserRound,
  ShieldCheck,
  LogOut,
} from 'lucide-react';

import type { AuthUser } from '@/lib/api';
import type { Section } from './types';

type TopbarProps = {
  section: Section;
  apiOnline: boolean | null;
  dark: boolean;
  user: AuthUser;
  onToggleTheme: () => void;
  onOpenMenu: () => void;
  onLogout: () => void;
}

export default function Topbar({
  section,
  apiOnline,
  dark,
  user,
  onToggleTheme,
  onOpenMenu,
  onLogout,
}: TopbarProps) {
  const [profileOpen, setProfileOpen] = useState(false);
  const profileRef = useRef<HTMLDivElement>(null);

  const firstInitial = user.first_name.trim().charAt(0).toUpperCase();
  const fullName = `${user.first_name} ${user.last_name}`;

  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (
        profileRef.current &&
        !profileRef.current.contains(event.target as Node)
      ) {
        setProfileOpen(false);
      }
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === 'Escape') setProfileOpen(false);
    }

    document.addEventListener('mousedown', handleOutsideClick);
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('mousedown', handleOutsideClick);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  return (
    <header className="topbar">
      <div className="top-left">
        <button
          className="icon-button mobile-menu"
          onClick={onOpenMenu}
          aria-label="Open navigation"
          title="Open navigation"
        >
          <Menu size={19} />
        </button>

        <div className="breadcrumbs">
          <span>Workspace</span>
          <span>/</span>
          <b>{section}</b>
        </div>
      </div>

      <div className="top-right">
        <div className="status">
          <i className={apiOnline === false ? 'offline' : ''} />
          {apiOnline === true
            ? 'API connected'
            : apiOnline === false
              ? 'API offline'
              : 'Connecting'}
        </div>

        <button
          className="icon-button"
          onClick={onToggleTheme}
          aria-label="Toggle theme"
          title="Toggle theme"
        >
          {dark ? <Sun size={17} /> : <Moon size={17} />}
        </button>

        <div className="profile-menu-container" ref={profileRef}>
          <button
            type="button"
            className="top-avatar"
            onClick={() => setProfileOpen((open) => !open)}
            aria-label="Open account menu"
            aria-expanded={profileOpen}
            aria-haspopup="true"
            title={fullName}
          >
            {firstInitial}
          </button>

          {profileOpen && (
            <div className="account-dropdown">
              <div className="account-dropdown-header">
                <div className="account-dropdown-avatar">{firstInitial}</div>
                <div className="account-dropdown-identity">
                  <strong>{fullName}</strong>
                  <span>{user.email}</span>
                </div>
              </div>

              <div className="account-dropdown-status">
                <ShieldCheck size={15} />
                <span>
                  {user.is_active ? 'Active account' : 'Inactive account'}
                </span>
              </div>

              <div className="account-dropdown-divider" />

              <Link
                href="/profile"
                className="account-dropdown-item"
                onClick={() => setProfileOpen(false)}
              >
                <UserRound size={16} />
                <span>My profile</span>
              </Link>

              <button
                type="button"
                className="account-dropdown-item account-logout"
                onClick={() => {
                  setProfileOpen(false);
                  onLogout();
                }}
              >
                <LogOut size={16} />
                <span>Logout</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
