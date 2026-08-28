'use client';

import { User } from '@/lib/types';
import Avatar from './Avatar';
import FollowButton from './FollowButton';
import { useRouter } from 'next/navigation';

interface UserCardProps {
  user: User;
  showFollowButton?: boolean;
}

export default function UserCard({ user, showFollowButton }: UserCardProps) {
  const router = useRouter();

  const handleClick = () => {
    router.push(`/profile/${user.username}`);
  };

  return (
    <div 
      onClick={handleClick}
      className="flex items-center gap-3 p-3 hover:bg-gray-50 rounded-xl cursor-pointer transition-colors"
    >
      <Avatar src={user.avatar_url} username={user.username} size="sm" />
      <div className="flex-1 min-w-0">
        <p className="font-semibold text-gray-900 truncate">{user.display_name}</p>
        <p className="text-gray-500 text-sm truncate">@{user.username}</p>
      </div>
      {showFollowButton && user.is_following !== undefined && (
        <div onClick={e => e.stopPropagation()}>
          <FollowButton username={user.username} initialIsFollowing={user.is_following} />
        </div>
      )}
    </div>
  );
}
