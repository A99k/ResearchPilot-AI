import {
  Activity,
  Sparkles,
  UserRound,
  LogOut,
} from 'lucide-react';
import Link from 'next/link';

import type { AuthUser } from '@/lib/api';

import type {
  NavigationItem,
  Section,
} from './types';

type SidebarProps = {
  navigation: NavigationItem[];
  activeSection: Section;
  documentCount: number;
  mobileMenu: boolean;
  user: AuthUser;
  onNavigate: (section: Section) => void;
  onClose: () => void;
  onLogout: () => void;
};

export default function Sidebar({
  navigation,
  activeSection,
  documentCount,
  mobileMenu,
  user,
  onNavigate,
  onClose,
  onLogout,
}: SidebarProps) {
  const groups = [...new Set(navigation.map(item => item.group))];
  const firstInitial = user.first_name.trim().charAt(0).toUpperCase();

  return (
    <aside className={`sidebar ${mobileMenu ? 'mobile-open' : ''}`}>
      <div className="brand">
        <div className="brand-mark">
          <Sparkles size={18} />
        </div>

        <div>
          <b>ResearchPilot</b>
          <span>AI RESEARCH WORKSPACE</span>
        </div>

        <button
          className="icon-button collapse"
          onClick={onClose}
          aria-label="Collapse sidebar"
          title="Collapse sidebar"
        >
          ×
        </button>
      </div>


      <div className="side-nav">
        {groups.map(group => (
          <div key={group}>
            <div className="nav-label">{group}</div>

            {navigation
              .filter(item => item.group === group)
              .map(item => {
                const Icon = item.icon;

                return (
                  <button
                    key={item.name}
                    className={`nav-item ${
                      activeSection === item.name ? 'active' : ''
                    }`}
                    onClick={() => onNavigate(item.name)}
                  >
                    <Icon size={17} />
                    <span>{item.name}</span>

                    {item.name === 'Documents' && (
                      <small>{documentCount}</small>
                    )}
                  </button>
                );
              })}
          </div>
        ))}
      </div>

      <div className="sidebar-bottom">
        <div className="storage">
          <Activity size={16} />
          <div>
            <b>Research library</b>
            <small>{documentCount} indexed documents</small>
          </div>
        </div>

        <div className="profile">
          <div className="profile-avatar">{firstInitial}</div>
          <div>
            <b>{user.first_name} {user.last_name}</b>
            <small>{user.email}</small>
          </div>
        </div>

        <Link href="/profile" className="nav-item profile-action">
          <UserRound size={16} />
          <span>My profile</span>
        </Link>

        <button className="nav-item profile-action" onClick={onLogout}>
          <LogOut size={16} />
          <span>Logout</span>
        </button>
      </div>
    </aside>
  );
}
