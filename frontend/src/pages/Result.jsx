import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import { Award, CheckCircle, XCircle, Home, ArrowRight } from 'lucide-react';

const Result = () => {
  const { attemptId } = useParams();
  const navigate = useNavigate();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchResult = async () => {
      try {
        const res = await api.get(`/results/${attemptId}`);
        setResult(res.data);
      } catch (error) {
        console.error('Error fetching result', error);
      } finally {
        setLoading(false);
      }
    };
    fetchResult();
  }, [attemptId]);

  if (loading) return <div className="flex h-screen items-center justify-center text-white">Loading results...</div>;
  if (!result) return <div className="flex h-screen items-center justify-center text-white">Result not found.</div>;

  return (
    <div className="min-h-screen bg-background py-12 px-4 flex flex-col items-center justify-center">
      <div className="max-w-2xl w-full space-y-6">
        
        <div className="text-center space-y-4">
          <div className="mx-auto w-20 h-20 bg-success/20 rounded-full flex items-center justify-center animate-bounce">
            <Award className="w-10 h-10 text-success" />
          </div>
          <h1 className="text-3xl font-bold text-white">Assessment Completed!</h1>
          <p className="text-gray-400">Here's how you performed on {result.title}</p>
        </div>

        <div className="card mt-8">
          <div className="text-center mb-8 pb-8 border-b border-white/5">
            <div className="inline-flex items-baseline gap-2">
              <span className="text-6xl font-bold text-primary">{result.score}</span>
              <span className="text-2xl text-gray-500">/ {result.total_marks}</span>
            </div>
            <div className="mt-2 text-xl font-medium text-white">
              Score: {result.percentage}%
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-surface/50 p-4 rounded-xl text-center border border-white/5">
              <p className="text-gray-400 text-sm mb-1">Proficiency Level</p>
              <p className="font-semibold text-white">{result.proficiencyLevel}</p>
            </div>
            
            <div className="bg-success/10 p-4 rounded-xl text-center border border-success/20">
              <p className="text-success/80 text-sm mb-1 flex items-center justify-center gap-2">
                <CheckCircle className="w-4 h-4"/> Correct
              </p>
              <p className="font-semibold text-success">{result.correctAnswers}</p>
            </div>
            
            <div className="bg-error/10 p-4 rounded-xl text-center border border-error/20">
              <p className="text-error/80 text-sm mb-1 flex items-center justify-center gap-2">
                <XCircle className="w-4 h-4"/> Incorrect
              </p>
              <p className="font-semibold text-error">{result.incorrectAnswers}</p>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button
              onClick={() => navigate('/dashboard')}
              className="btn-primary flex items-center justify-center gap-2 px-8"
            >
              <Home className="w-5 h-5" /> Go to Dashboard
            </button>
            <button
              onClick={() => navigate('/assessment')}
              className="btn-secondary flex items-center justify-center gap-2 px-8"
            >
              Take Another <ArrowRight className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Result;
