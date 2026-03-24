import { clsx } from 'clsx';

const colorMap = {
  green: 'bg-green-100 text-green-800',
  blue: 'bg-blue-100 text-blue-800',
  yellow: 'bg-yellow-100 text-yellow-800',
  red: 'bg-red-100 text-red-800',
  gray: 'bg-gray-100 text-gray-800',
  purple: 'bg-purple-100 text-purple-800',
  indigo: 'bg-indigo-100 text-indigo-800',
  orange: 'bg-orange-100 text-orange-800',
};

const recommendationColors = {
  strong_match: 'green',
  good_match: 'blue',
  moderate_match: 'yellow',
  weak_match: 'orange',
  poor_match: 'red',
};

const statusColors = {
  parsed: 'green',
  pending: 'yellow',
  error: 'red',
  processing: 'blue',
};

export default function Badge({ children, color = 'gray', className = '' }) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
        colorMap[color] || colorMap.gray,
        className
      )}
    >
      {children}
    </span>
  );
}

export function RecommendationBadge({ recommendation }) {
  const color = recommendationColors[recommendation] || 'gray';
  const label = recommendation?.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()) || 'Unknown';
  return <Badge color={color}>{label}</Badge>;
}

export function StatusBadge({ status }) {
  const color = statusColors[status] || 'gray';
  return <Badge color={color}>{status}</Badge>;
}
