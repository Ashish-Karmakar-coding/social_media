'use client';

import { Post } from '@/lib/types';
import Avatar from './Avatar';
import { formatRelativeTime } from '@/lib/utils';
import { api } from '@/lib/api';
import Link from 'next/link';

interface PostCardProps {
  post: Post;
  onDelete?: () => void;
  currentUserId?: string;
}

export default function PostCard({ post, onDelete, currentUserId }: PostCardProps) {
  const isAuthor = currentUserId === post.author_id;

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this post?')) return;
    try {
      await api.delete(`/posts/${post.id}`);
      if (onDelete) onDelete();
    } catch (err) {
      console.error('Failed to delete post', err);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 mb-3">
      <div className="flex items-center justify-between mb-3">
        <Link href={`/profile/${post.author_username}`} className="flex items-center gap-2 hover:opacity-80">
          <Avatar src={post.author_avatar_url} username={post.author_username} size="xs" />
          <div className="flex items-center gap-1.5">
            <span className="font-semibold text-gray-900">{post.author_display_name}</span>
            <span className="text-gray-500 text-sm">@{post.author_username}</span>
          </div>
        </Link>
        <div className="flex items-center gap-3">
          <span className="text-xs text-gray-400">{formatRelativeTime(post.created_at)}</span>
          {isAuthor && onDelete && (
            <button
              onClick={handleDelete}
              className="text-gray-400 hover:text-red-500 transition-colors"
              title="Delete post"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
            </button>
          )}
        </div>
      </div>

      <div className="mt-2">
        {post.type === 'text' && (
          <p className="text-gray-800 whitespace-pre-wrap">{post.text}</p>
        )}
        
        {post.type === 'image' && post.image_url && (
          <div>
            <img 
              src={post.image_url} 
              alt="Post image" 
              className="mt-2 w-full rounded-lg object-cover max-h-96" 
            />
            {post.caption && (
              <p className="mt-2 text-gray-800 text-sm">{post.caption}</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
