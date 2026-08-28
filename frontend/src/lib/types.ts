export interface User {
  id: string;
  username: string;
  display_name: string;
  avatar_url: string | null;
  bio: string | null;
  email?: string;
  post_count?: number;
  friend_count?: number;
  is_following?: boolean;
}

export interface Post {
  id: string;
  author_id: string;
  author_username: string;
  author_display_name: string;
  author_avatar_url: string | null;
  type: 'text' | 'image';
  text: string | null;
  caption: string | null;
  image_url: string | null;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}
