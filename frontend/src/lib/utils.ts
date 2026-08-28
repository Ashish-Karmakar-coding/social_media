export function formatRelativeTime(dateStr: string): string {
  const now = new Date();
  const date = new Date(dateStr);
  const diffMs = now.getTime() - date.getTime();
  const diffSec = Math.floor(diffMs / 1000);
  const diffMin = Math.floor(diffSec / 60);
  const diffHr = Math.floor(diffMin / 60);
  const diffDay = Math.floor(diffHr / 24);
  const diffWk = Math.floor(diffDay / 7);
  if (diffSec < 60) return 'just now';
  if (diffMin < 60) return `${diffMin}m ago`;
  if (diffHr < 24) return `${diffHr}h ago`;
  if (diffDay < 7) return `${diffDay}d ago`;
  return `${diffWk}w ago`;
}

export function getAvatarColor(username: string): string {
  const colors = [
    'bg-red-400','bg-orange-400','bg-amber-400','bg-yellow-400',
    'bg-lime-400','bg-green-400','bg-emerald-400','bg-teal-400',
    'bg-cyan-400','bg-sky-400','bg-blue-400','bg-indigo-400',
    'bg-violet-400','bg-purple-400','bg-pink-400',
  ];
  let hash = 0;
  for (let i = 0; i < username.length; i++) hash += username.charCodeAt(i);
  return colors[hash % colors.length];
}
