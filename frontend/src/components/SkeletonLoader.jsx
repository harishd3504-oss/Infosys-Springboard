import React from 'react';

export default function SkeletonLoader({ count = 3, height = "h-24" }) {
  return (
    <div className="space-y-4 w-full">
      {Array.from({ length: count }).map((_, idx) => (
        <div
          key={idx}
          className={`${height} w-full bg-gray-200 dark:bg-zinc-800 rounded-2xl animate-pulse`}
        />
      ))}
    </div>
  );
}
