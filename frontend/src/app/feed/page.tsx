'use client';

import { useEffect, useState, useRef, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { isLoggedIn, getStoredUser } from '@/lib/auth';
import { api } from '@/lib/api';
import type { Post, User } from '@/lib/types';
import Navbar from '@/components/Navbar';
import PostCard from '@/components/PostCard';
import NewPostModal from '@/components/NewPostModal';

export default function FeedPage() {
  const router = useRouter();
  const [posts, setPosts] = useState<Post[]>([]);
  const [skip, setSkip] = useState(0);
  const [loading, setLoading] = useState(true);
  const [hasMore, setHasMore] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  
  const sentinelRef = useRef<HTMLDivElement>(null);
  const limit = 10;

  useEffect(() => {
    if (!isLoggedIn()) {
      router.replace('/login');
    } else {
      setCurrentUser(getStoredUser());
      fetchPosts(0);
    }
  }, [router]);

  const fetchPosts = async (currentSkip: number) => {
    try {
      const newPosts = await api.get<Post[]>(`/feed?skip=${currentSkip}&limit=${limit}`);
      if (newPosts.length < limit) {
        setHasMore(false);
      }
      setPosts(prev => currentSkip === 0 ? newPosts : [...prev, ...newPosts]);
      setSkip(currentSkip + limit);
    } catch (err) {
      console.error('Failed to fetch feed', err);
    } finally {
      setLoading(false);
    }
  };

  const loadMore = useCallback(() => {
    if (!loading && hasMore) {
      fetchPosts(skip);
    }
  }, [loading, hasMore, skip]);

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      if (entries[0].isIntersecting) {
        loadMore();
      }
    });

    if (sentinelRef.current) {
      observer.observe(sentinelRef.current);
    }

    return () => observer.disconnect();
  }, [loadMore]);

  const handlePostCreated = (newPost: Post) => {
    setPosts(prev => [newPost, ...prev]);
  };

  const handlePostDeleted = (postId: string) => {
    setPosts(prev => prev.filter(p => p.id !== postId));
  };

  if (!currentUser) return null;

  return (
    <div className="min-h-screen bg-gray-50 pb-20">
      <Navbar />
      
      <main className="max-w-2xl mx-auto py-6 px-4">
        {loading && skip === 0 ? (
          <div className="flex justify-center mt-10">
            <div className="animate-spin border-4 border-blue-600 border-t-transparent rounded-full w-8 h-8"></div>
          </div>
        ) : (
          <>
            {posts.length === 0 ? (
              <div className="text-center mt-10 text-gray-500">
                <p className="mb-2">Your feed is empty.</p>
                <p>Follow some users or create a new post to get started!</p>
              </div>
            ) : (
              posts.map(post => (
                <PostCard 
                  key={post.id} 
                  post={post} 
                  onDelete={() => handlePostDeleted(post.id)}
                  currentUserId={currentUser.id}
                />
              ))
            )}
            
            <div ref={sentinelRef} className="h-10 flex justify-center items-center">
              {loading && skip > 0 && (
                <div className="animate-spin border-4 border-blue-600 border-t-transparent rounded-full w-6 h-6"></div>
              )}
            </div>
          </>
        )}
      </main>

      <button
        onClick={() => setModalOpen(true)}
        className="fixed bottom-6 right-6 bg-blue-600 hover:bg-blue-700 text-white rounded-full w-14 h-14 flex items-center justify-center shadow-lg text-3xl font-light transition-transform hover:scale-105 z-40"
      >
        +
      </button>

      <NewPostModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreated={handlePostCreated}
      />
    </div>
  );
}
