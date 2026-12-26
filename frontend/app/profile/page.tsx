'use client';

import { useEffect, useState, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowLeft, Mail, UserRound, Save } from 'lucide-react';
import Link from 'next/link';

import { useAuth } from '@/context/AuthContext';
import type { AuthUser } from '@/lib/api';

type ProfileEditorProps = {
  user: AuthUser;
  updateProfile: (payload: {
    first_name: string;
    last_name: string;
  }) => Promise<AuthUser>;
};

function ProfileEditor({ user, updateProfile }: ProfileEditorProps) {
  const [firstName, setFirstName] = useState(user.first_name);
  const [lastName, setLastName] = useState(user.last_name);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setSuccess('');

    if (!firstName.trim() || !lastName.trim()) {
      setError('First name and last name are required.');
      return;
    }

    setSaving(true);

    try {
      await updateProfile({
        first_name: firstName.trim(),
        last_name: lastName.trim(),
      });
      setSuccess('Your profile has been updated successfully.');
    } catch (reason) {
      setError(
        reason instanceof Error
          ? reason.message
          : 'Unable to update your profile.'
      );
    } finally {
      setSaving(false);
    }
  }

  const initials =
    `${user.first_name.charAt(0)}${user.last_name.charAt(0)}`.toUpperCase();

  return (
    <main className="profile-page">
      <div className="profile-container">
        <Link href="/" className="profile-back">
          <ArrowLeft size={16} />
          Back to workspace
        </Link>

        <div className="page-intro">
          <span className="eyebrow">ACCOUNT SETTINGS</span>
          <h1>My profile</h1>
          <p>Manage your personal information and account details.</p>
        </div>

        <section className="profile-card">
          <div className="profile-header">
            <div className="profile-large-avatar">{initials}</div>
            <div>
              <h2>{user.first_name} {user.last_name}</h2>
              <p>{user.email}</p>
              <span className="profile-status">Active account</span>
            </div>
          </div>

          <div className="profile-divider" />

          <h3>Personal information</h3>
          <p className="profile-description">
            Update the name associated with your ResearchPilot account.
          </p>

          {error && <div className="alert">{error}</div>}
          {success && <div className="profile-success">{success}</div>}

          <form className="auth-form profile-form" onSubmit={handleSubmit}>
            <label htmlFor="firstName">First name</label>
            <div className="auth-input">
              <UserRound size={16} />
              <input
                id="firstName"
                value={firstName}
                onChange={event => setFirstName(event.target.value)}
                maxLength={100}
                required
              />
            </div>

            <label htmlFor="lastName">Last name</label>
            <div className="auth-input">
              <UserRound size={16} />
              <input
                id="lastName"
                value={lastName}
                onChange={event => setLastName(event.target.value)}
                maxLength={100}
                required
              />
            </div>

            <label htmlFor="email">Email address</label>
            <div className="auth-input profile-readonly">
              <Mail size={16} />
              <input
                id="email"
                type="email"
                value={user.email}
                readOnly
              />
            </div>

            <small className="profile-hint">
              Your registered email address cannot currently be changed.
            </small>

            <button
              type="submit"
              className="button primary profile-save"
              disabled={saving}
            >
              <Save size={15} />
              {saving ? 'Saving changes...' : 'Save changes'}
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}

export default function ProfilePage() {
  const router = useRouter();
  const { user, loading, updateProfile } = useAuth();

  useEffect(() => {
    if (!loading && !user) {
      router.replace('/login');
    }
  }, [loading, user, router]);

  if (loading || !user) {
    return <main className="auth-page">Loading profile...</main>;
  }

  return (
    <ProfileEditor
      key={user.id}
      user={user}
      updateProfile={updateProfile}
    />
  );
}
