import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'SocialApp',
  description: 'A minimal social media app',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
