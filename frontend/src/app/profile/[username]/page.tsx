'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { isLoggedIn, getStoredUser, storeUser } from '@/lib/auth';
import { api } from '@/lib/api';
import type { User, Post } from '@/lib/types';
import Navbar from '@/components/Navbar';
import Avatar from '@/components/Avatar';
import FollowButton from '@/components/FollowButton';
import PostCard from '@/components/PostCard';
import Link from 'next/link';

export default function ProfilePage({ params }: { params: { username: string } }) {
  const router = useRouter();
  const [profile, setProfile] = useState<User | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [friends, setFriends] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({ display_name: '', bio: '' });

  useEffect(() => {
    if (!isLoggedIn()) {
      router.replace('/login');
      return;
    }
    
    setCurrentUser(getStoredUser());
    
    const fetchProfileData = async () => {
      try {
        const [prof, userPosts, userFriends] = await Promise.all([
          api.get<User>(`/users/${params.username}`),
          api.get<Post[]>(`/users/${params.username}/posts`),
          api.get<User[]>(`/users/${params.username}/friends`)
        ]);
        
        setProfile(prof);
        setEditForm({ display_name: prof.display_name, bio: prof.bio || '' });
        setPosts(userPosts);
        setFriends(userFriends);
      } catch (err) {
        console.error('Failed to load profile', err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchProfileData();
  }, [params.username, router]);

  const isOwnProfile = currentUser?.username === params.username;

  const handleEditSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const updatedUser = await api.patch<User>('/users/me', {
        display_name: editForm.display_name,
        bio: editForm.bio
      });
      setProfile(updatedUser);
      storeUser(updatedUser);
      setEditing(false);
    } catch (err) {
      console.error('Failed to update profile', err);
    }
  };

  const handlePostDeleted = (postId: string) => {
    setPosts(prev => prev.filter(p => p.id !== postId));
    if (profile) {
      setProfile({ ...profile, post_count: (profile.post_count || 1) - 1 });
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex justify-center mt-20">
          <div className="animate-spin border-4 border-blue-600 border-t-transparent rounded-full w-8 h-8"></div>
        </div>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="text-center mt-20 text-gray-500">User not found</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 pb-20">
      <Navbar />
      
      <main className="max-w-2xl mx-auto py-6 px-4">
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 mb-6">
          <div className="flex justify-between items-start mb-4">
            <Avatar src={profile.avatar_url} username={profile.username} size="lg" />
            
            {isOwnProfile ? (
              <button 
                onClick={() => setEditing(!editing)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50"
              >
                {editing ? 'Cancel' : 'Edit Profile'}
              </button>
            ) : (
              <FollowButton 
                username={profile.username} 
                initialIsFollowing={profile.is_following || false} 
                onToggle={(isFollowing) => {
                  setProfile(prev => prev ? { 
                    ...prev, 
                    is_following: isFollowing,
                    friend_count: (prev.friend_count || 0) + (isFollowing ? 1 : -1)
                  } : null);
                }}
              />
            )}
          </div>
          
          {editing ? (
            <form onSubmit={handleEditSubmit} className="mt-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Display Name</label>
                <input
                  type="text"
                  value={editForm.display_name}
                  onChange={e => setEditForm({ ...editForm, display_name: e.target.value })}
                  className="mt-1 block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-blue-500 focus:border-blue-500"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Bio</label>
                <textarea
                  value={editForm.bio}
                  onChange={e => setEditForm({ ...editForm, bio: e.target.value })}
                  className="mt-1 block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm resize-none focus:ring-blue-500 focus:border-blue-500 h-20"
                />
              </div>
              <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700">
                Save
              </button>
            </form>
          ) : (
            <>
              <h1 className="text-xl font-bold text-gray-900">{profile.display_name}</h1>
              <p className="text-gray-500 mb-2">@{profile.username}</p>
              {profile.bio && <p className="text-gray-700 text-sm mb-4 whitespace-pre-wrap">{profile.bio}</p>}
              
              <div className="flex gap-4 text-sm mt-4 pt-4 border-t border-gray-100">
                <div className="font-semibold">{profile.post_count} <span className="text-gray-500 font-normal">Posts</span></div>
                <div className="font-semibold">{profile.friend_count} <span className="text-gray-500 font-normal">Friends</span></div>
              </div>
            </>
          )}
        </div>

        {friends.length > 0 && (
          <div className="mb-6">
            <h2 className="text-sm font-semibold text-gray-900 mb-3 px-1">Following</h2>
            <div className="flex gap-4 overflow-x-auto pb-2 px-1 scrollbar-hide">
              {friends.map(friend => (
                <Link key={friend.id} href={`/profile/${friend.username}`} className="flex flex-col items-center gap-1 min-w-[72px] hover:opacity-80">
                  <Avatar src={friend.avatar_url} username={friend.username} size="md" />
                  <span className="text-xs text-gray-600 truncate w-full text-center">@{friend.username}</span>
                </Link>
              ))}
            </div>
          </div>
        )}

        <div>
          <h2 className="text-lg font-bold text-gray-900 mb-4 px-1">Posts</h2>
          {posts.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No posts yet.</p>
          ) : (
            posts.map(post => (
              <PostCard 
                key={post.id} 
                post={post} 
                onDelete={isOwnProfile ? () => handlePostDeleted(post.id) : undefined}
                currentUserId={currentUser?.id}
              />
            ))
          )}
        </div>
      </main>
    </div>
  );
}
