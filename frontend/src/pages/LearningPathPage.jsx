import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { learningPathService } from '../services/api';
import AppLayout from '../layouts/AppLayout';
import SkeletonLoader from '../components/SkeletonLoader';
import { 
  CheckCircle2, Play, Lock, BookOpen, Route, Sparkles, Award 
} from 'lucide-react';

export default function LearningPathPage() {
  const [pathData, setPathData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    learningPathService.getLearningPath()
      .then(res => setPathData(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <AppLayout>
        <div className="max-w-4xl mx-auto py-6 space-y-6">
          <SkeletonLoader count={3} height="h-36" />
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="max-w-4xl mx-auto py-6 space-y-8">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/60 text-emerald-700 dark:text-emerald-400 text-xs font-semibold">
            <Route className="w-3.5 h-3.5" />
            <span>Assigned Level: {pathData?.assigned_level || 'Beginner'}</span>
          </div>
          <h1 className="text-3xl font-extrabold text-gray-900 dark:text-white">
            Personalized Learning Path ({pathData?.target_language || 'English'})
          </h1>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Step-by-step roadmap tailored to your initial literacy placement assessment.
          </p>
        </div>

        {/* Modules Timeline */}
        <div className="space-y-8 relative">
          
          {pathData?.modules?.map((mod, modIdx) => (
            <div key={modIdx} className="claude-card p-6 sm:p-8 space-y-6 relative border-emerald-100/80 dark:border-zinc-800">
              
              {/* Module Header */}
              <div className="flex items-center justify-between border-b border-gray-100 dark:border-zinc-800 pb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-emerald-600 text-white font-extrabold flex items-center justify-center text-base shadow-md shadow-emerald-600/20">
                    {modIdx + 1}
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-gray-900 dark:text-white">{mod.title}</h3>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{mod.description}</p>
                  </div>
                </div>
                <span className="text-xs px-3 py-1 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-semibold">
                  Category: {mod.category}
                </span>
              </div>

              {/* Lesson Nodes Grid */}
              <div className="grid sm:grid-cols-2 gap-4">
                {mod.lessons?.map((les, lesIdx) => (
                  <div
                    key={les.id || lesIdx}
                    className={`p-4 rounded-xl border transition-all flex items-center justify-between gap-3 ${
                      les.is_completed
                        ? 'bg-emerald-50/60 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-900/40'
                        : 'bg-white dark:bg-zinc-800/80 border-gray-200 dark:border-zinc-700'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ${
                        les.is_completed
                          ? 'bg-emerald-600 text-white'
                          : 'bg-gray-100 dark:bg-zinc-700 text-gray-600 dark:text-gray-300'
                      }`}>
                        {les.is_completed ? <CheckCircle2 className="w-4 h-4" /> : lesIdx + 1}
                      </div>
                      <div>
                        <h4 className="font-bold text-sm text-gray-900 dark:text-white">{les.title}</h4>
                        <span className="text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold">
                          +{les.xp_reward || 20} XP
                        </span>
                      </div>
                    </div>

                    <Link
                      to={`/lessons/${les.id}`}
                      className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs shadow-sm transition-all flex items-center gap-1.5"
                    >
                      <Play className="w-3.5 h-3.5 fill-white" />
                      {les.is_completed ? 'Review' : 'Start'}
                    </Link>
                  </div>
                ))}
              </div>

            </div>
          ))}

        </div>

      </div>
    </AppLayout>
  );
}
