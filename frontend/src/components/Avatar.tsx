'use client';
import { getAvatarColor } from '@/lib/utils';
import Image from 'next/image';

interface AvatarProps {
  src: string | null;
  username: string;
  size?: 'xs' | 'sm' | 'md' | 'lg';
}

const sizeClasses = {
  xs: 'w-7 h-7 text-xs',
  sm: 'w-9 h-9 text-sm',
  md: 'w-12 h-12 text-base',
  lg: 'w-20 h-20 text-2xl',
};

export default function Avatar({ src, username, size = 'md' }: AvatarProps) {
  const containerClass = `rounded-full flex items-center justify-center font-semibold text-white overflow-hidden relative shrink-0 ${sizeClasses[size]}`;

  if (src) {
    return (
      <div className={containerClass}>
        <img src={src} alt={username} className="w-full h-full object-cover" />
      </div>
    );
  }

  const bgColor = getAvatarColor(username || '?');
  return (
    <div className={`${containerClass} ${bgColor}`}>
      {username ? username.charAt(0).toUpperCase() : '?'}
    </div>
  );
}
