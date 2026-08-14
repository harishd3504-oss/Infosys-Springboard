import React, { useState, useEffect } from 'react';
import { progressService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, LineChart, Line 
} from 'recharts';
import { BarChart2, Flame, Award, Trophy, BookOpen, CheckCircle2 } from 'lucide-react';

export default function ProgressPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    progressService.getProgress()
      .then(res => setData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) {
    return (
      <AppLayout>
        <div className="max-w-5xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-40" />
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="max-w-5xl mx-auto py-6 space-y-8">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-3xl font-extrabold text-gray-900 dark:text-white">
            Learning Analytics & Progress Reports
          </h1>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Track your literacy proficiency across reading, writing, listening, speaking, and quiz accuracy.
          </p>
        </div>

        {/* Top Summary Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="claude-card p-5 text-center">
            <p className="text-xs text-gray-500 font-semibold uppercase">Lessons Completed</p>
            <p className="text-3xl font-black text-emerald-600 mt-1">{data.lessons_completed}</p>
          </div>
          <div className="claude-card p-5 text-center">
            <p className="text-xs text-gray-500 font-semibold uppercase">Quizzes Attempted</p>
            <p className="text-3xl font-black text-teal-600 mt-1">{data.quizzes_taken}</p>
          </div>
          <div className="claude-card p-5 text-center">
            <p className="text-xs text-gray-500 font-semibold uppercase">Avg Speaking Score</p>
            <p className="text-3xl font-black text-emerald-600 mt-1">{data.avg_speaking_score}%</p>
          </div>
          <div className="claude-card p-5 text-center">
            <p className="text-xs text-gray-500 font-semibold uppercase">Total XP</p>
            <p className="text-3xl font-black text-amber-500 mt-1">{data.xp}</p>
          </div>
        </div>

        {/* Recharts Analytics Charts */}
        <div className="grid md:grid-cols-2 gap-6">
          
          {/* Skill Breakdown Bar Chart */}
          <div className="claude-card p-6 space-y-4">
            <h3 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-emerald-600" />
              Skill Proficiency Breakdown (%)
            </h3>

            <div className="h-64 w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.skill_breakdown}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="skill" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#10b981" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Weekly Activity Line Chart */}
          <div className="claude-card p-6 space-y-4">
            <h3 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Flame className="w-5 h-5 text-amber-500" />
              Weekly XP Activity Trend
            </h3>

            <div className="h-64 w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.weekly_trend}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="xp" stroke="#f59e0b" strokeWidth={3} dot={{ r: 5 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

        </div>

        {/* Full Achievements & Badges Grid */}
        <div className="claude-card p-6 space-y-6">
          <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
            <Trophy className="w-5 h-5 text-amber-500" />
            Platform Achievements
          </h3>

          <div className="grid sm:grid-cols-3 md:grid-cols-5 gap-4">
            {data.achievements?.map((ach) => (
              <div
                key={ach.id}
                className={`p-4 rounded-xl border text-center space-y-2 transition-all ${
                  ach.is_unlocked
                    ? 'bg-amber-50/60 dark:bg-amber-950/30 border-amber-200/80 dark:border-amber-900/40'
                    : 'bg-gray-50/50 dark:bg-zinc-800/40 border-gray-200/40 dark:border-zinc-700/40 opacity-60 grayscale'
                }`}
              >
                <span className="text-3xl block">{ach.icon}</span>
                <h4 className="font-bold text-xs text-gray-900 dark:text-white">{ach.name}</h4>
                <p className="text-[10px] text-gray-500 line-clamp-2">{ach.description}</p>
                <span className="text-[10px] font-bold text-amber-600 block">+{ach.xp_reward} XP</span>
              </div>
            ))}
          </div>
        </div>

      </div>
    </AppLayout>
  );
}
