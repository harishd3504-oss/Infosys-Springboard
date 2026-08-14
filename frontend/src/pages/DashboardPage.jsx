import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import StatCard from '../components/StatCard';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  BookOpen, Flame, Award, ArrowRight, Play, CheckCircle2, Sparkles, Clock, Star, Trophy
} from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    progressService.getDashboard()
      .then(res => setData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-6xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={4} height="h-28" />
        </div>
      </AppLayout>
    );
  }

  const continueLesson = data?.continue_lesson;
  const recommendedLesson = data?.recommended_lesson;

  return (
    <AppLayout>
      <div className="max-w-6xl mx-auto py-6 space-y-8">
        
        {/* Welcome Banner */}
        <div className="claude-card p-6 sm:p-8 bg-gradient-to-r from-emerald-900 via-emerald-800 to-teal-900 text-white rounded-3xl relative overflow-hidden shadow-xl">
          <div className="relative z-10 max-w-xl space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 backdrop-blur-md text-xs font-medium text-emerald-200">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Level: {data?.current_level || 'Beginner'}</span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
              Welcome back, {user?.full_name || 'Learner'}!
            </h1>
            <p className="text-emerald-100 text-sm leading-relaxed">
              You are learning <strong>{data?.learning_language || 'English'}</strong>. Keep up your daily momentum!
            </p>
          </div>
        </div>

        {/* Gamification Metric Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            icon={Flame}
            label="Daily Streak"
            value={`${data?.streak_days || 1} Days`}
            subtext="Consistent Learner"
            color="amber"
          />
          <StatCard
            icon={Award}
            label="Total XP Earned"
            value={`${data?.xp || 0} XP`}
            subtext="Keep practicing!"
            color="emerald"
          />
          <StatCard
            icon={BookOpen}
            label="Current Level"
            value={data?.current_level || 'Beginner'}
            subtext="Auto-placed by assessment"
            color="teal"
          />
          <StatCard
            icon={Trophy}
            label="Badges Unlocked"
            value={`${data?.badges?.length || 1} Badges`}
            subtext="Milestones achieved"
            color="amber"
          />
        </div>

        {/* Continue Learning & Recommended Lesson */}
        <div className="grid md:grid-cols-2 gap-6">
          
          {/* Continue Learning Card */}
          <div className="claude-card p-6 space-y-4 border-emerald-100 dark:border-emerald-950">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider">
                Continue Learning
              </span>
              <Clock className="w-4 h-4 text-emerald-600" />
            </div>

            {continueLesson ? (
              <div className="space-y-3">
                <h3 className="text-xl font-bold text-gray-900 dark:text-white">
                  {continueLesson.title}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
                  {continueLesson.description}
                </p>
                <div className="flex items-center gap-2 pt-2">
                  <Link
                    to={`/lessons/${continueLesson.id}`}
                    className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-md shadow-emerald-600/20 transition-all flex items-center gap-2"
                  >
                    <Play className="w-4 h-4 fill-white" />
                    Resume Lesson
                  </Link>
                </div>
              </div>
            ) : (
              <p className="text-sm text-gray-500">All current level lessons completed!</p>
            )}
          </div>

          {/* Recommended Next Lesson Card */}
          <div className="claude-card p-6 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-teal-600 dark:text-teal-400 uppercase tracking-wider">
                AI Recommended Next Step
              </span>
              <Sparkles className="w-4 h-4 text-teal-600" />
            </div>

            {recommendedLesson ? (
              <div className="space-y-3">
                <h3 className="text-xl font-bold text-gray-900 dark:text-white">
                  {recommendedLesson.title}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
                  {recommendedLesson.description}
                </p>
                <div className="flex items-center gap-2 pt-2">
                  <Link
                    to={`/lessons/${recommendedLesson.id}`}
                    className="px-6 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold text-sm shadow-md shadow-teal-600/20 transition-all flex items-center gap-2"
                  >
                    Start Recommended
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                </div>
              </div>
            ) : (
              <p className="text-sm text-gray-500">Explore full learning path below.</p>
            )}
          </div>

        </div>

        {/* Badges Grid & Recent Activity */}
        <div className="grid md:grid-cols-3 gap-6">
          
          {/* Badges Grid */}
          <div className="md:col-span-2 claude-card p-6 space-y-4">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Trophy className="w-5 h-5 text-amber-500" />
              Achievements & Badges
            </h3>

            <div className="grid sm:grid-cols-3 gap-3">
              {data?.badges && data.badges.length > 0 ? (
                data.badges.map((b, i) => (
                  <div key={i} className="p-4 rounded-xl bg-amber-50/60 dark:bg-amber-950/30 border border-amber-200/60 dark:border-amber-900/40 text-center space-y-1">
                    <span className="text-3xl">{b.icon}</span>
                    <h4 className="font-bold text-sm text-gray-900 dark:text-white">{b.name}</h4>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{b.description}</p>
                  </div>
                ))
              ) : (
                <div className="p-4 rounded-xl bg-amber-50/60 dark:bg-amber-950/30 border border-amber-200/60 dark:border-amber-900/40 text-center space-y-1">
                  <span className="text-3xl">🌱</span>
                  <h4 className="font-bold text-sm text-gray-900 dark:text-white">First Steps</h4>
                  <p className="text-xs text-gray-500 dark:text-gray-400">Completed initial assessment!</p>
                </div>
              )}
            </div>
          </div>

          {/* Recent Activity Logs */}
          <div className="claude-card p-6 space-y-4">
            <h3 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <Clock className="w-5 h-5 text-gray-500" />
              Recent Activity
            </h3>

            <div className="space-y-3">
              {data?.recent_activity?.map((act, i) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-xl bg-gray-50 dark:bg-zinc-800/60 text-xs">
                  <div>
                    <p className="font-semibold text-gray-900 dark:text-white">{act.title}</p>
                    <p className="text-gray-500">{act.date}</p>
                  </div>
                  <span className="font-bold text-emerald-600 dark:text-emerald-400">{act.xp}</span>
                </div>
              ))}
            </div>
          </div>

        </div>

      </div>
    </AppLayout>
  );
}
