'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { getStoredUser, logout } from '@/lib/auth';
import { useState, useEffect } from 'react';
import Avatar from './Avatar';
import type { User } from '@/lib/types';

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    setUser(getStoredUser());
  }, []);

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-2xl mx-auto px-4 h-14 flex items-center justify-between">
        <div className="flex-1">
          <Link href="/feed" className="font-bold text-blue-600 text-lg">
            SocialApp
          </Link>
        </div>
        
        <div className="flex gap-6 justify-center">
          <Link 
            href="/feed" 
            className={`${pathname === '/feed' ? 'text-blue-600 font-semibold' : 'text-gray-500 hover:text-gray-900'}`}
          >
            Feed
          </Link>
          <Link 
            href="/search" 
            className={`${pathname === '/search' ? 'text-blue-600 font-semibold' : 'text-gray-500 hover:text-gray-900'}`}
          >
            Search
          </Link>
        </div>
        
        <div className="flex-1 flex justify-end items-center gap-4">
          {user && (
            <>
              <Link href={`/profile/${user.username}`}>
                <Avatar src={user.avatar_url} username={user.username} size="sm" />
              </Link>
              <button 
                onClick={handleLogout}
                className="text-gray-500 hover:text-gray-900 text-sm font-medium"
              >
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
