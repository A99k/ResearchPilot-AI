import {
  useCallback,
  useEffect,
  useState,
  useSyncExternalStore,
  type SetStateAction,
} from 'react';
import { api } from '@/lib/api';

const THEME_EVENT = 'atlas-theme-change';

function subscribe(callback: () => void) {
  window.addEventListener('storage', callback);
  window.addEventListener(THEME_EVENT, callback);

  return () => {
    window.removeEventListener('storage', callback);
    window.removeEventListener(THEME_EVENT, callback);
  };
}

function getThemeSnapshot() {
  return localStorage.getItem('atlas-theme') === 'dark';
}

function getServerThemeSnapshot() {
  return false;
}

export function useAppPreferences() {
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);
  const [mobileMenu, setMobileMenu] = useState(false);

  const dark = useSyncExternalStore(
    subscribe,
    getThemeSnapshot,
    getServerThemeSnapshot
  );

  const setDark = useCallback((next: SetStateAction<boolean>) => {
    const current = getThemeSnapshot();
    const value = typeof next === 'function' ? next(current) : next;

    localStorage.setItem('atlas-theme', value ? 'dark' : 'light');
    window.dispatchEvent(new Event(THEME_EVENT));
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  }, [dark]);

  useEffect(() => {
    api.health()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false));
  }, []);

  return {
    apiOnline,
    dark,
    setDark,
    mobileMenu,
    setMobileMenu,
  };
}
