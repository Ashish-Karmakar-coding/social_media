'use client';

import { useState } from 'react';
import { api } from '@/lib/api';

interface FollowButtonProps {
  username: string;
  initialIsFollowing: boolean;
  onToggle?: (isFollowing: boolean) => void;
}

export default function FollowButton({ username, initialIsFollowing, onToggle }: FollowButtonProps) {
  const [isFollowing, setIsFollowing] = useState(initialIsFollowing);
  const [loading, setLoading] = useState(false);
  const [isHovered, setIsHovered] = useState(false);

  const handleClick = async (e: React.MouseEvent) => {
    e.stopPropagation();
    if (loading) return;

    setLoading(true);
    try {
      if (isFollowing) {
        await api.delete(`/friends/${username}/follow`);
        setIsFollowing(false);
        if (onToggle) onToggle(false);
      } else {
        await api.post(`/friends/${username}/follow`, {});
        setIsFollowing(true);
        if (onToggle) onToggle(true);
      }
    } catch (err) {
      console.error('Failed to toggle follow status', err);
    } finally {
      setLoading(false);
    }
  };

  if (isFollowing) {
    return (
      <button
        disabled={loading}
        onClick={handleClick}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
        className="w-24 px-3 py-1.5 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 bg-white hover:border-red-300 hover:text-red-600 hover:bg-red-50 transition-colors disabled:opacity-50"
      >
        {loading ? '...' : isHovered ? 'Unfollow' : 'Following'}
      </button>
    );
  }

  return (
    <button
      disabled={loading}
      onClick={handleClick}
      className="w-24 px-3 py-1.5 rounded-lg text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 transition-colors disabled:opacity-50"
    >
      {loading ? '...' : 'Follow'}
    </button>
  );
}
