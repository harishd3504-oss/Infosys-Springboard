import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { ArrowLeft, ArrowRight, CheckCircle } from 'lucide-react';

const Assessment = () => {
  const [assessment, setAssessment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchAssessment = async () => {
      try {
        // Fetch first assessment for milestone 1
        const res = await api.get('/assessments/1');
        setAssessment(res.data);
      } catch (error) {
        console.error('Error fetching assessment', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAssessment();
  }, []);

  const handleSelectOption = (optionId) => {
    const questionId = assessment.questions[currentQuestionIndex].id;
    setAnswers({ ...answers, [questionId]: optionId });
  };

  const handleNext = () => {
    if (currentQuestionIndex < assessment.questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    }
  };

  const handlePrevious = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const handleSubmit = async () => {
    if (!window.confirm('Are you sure you want to submit the assessment?')) return;
    
    setSubmitting(true);
    try {
      const res = await api.post(`/assessments/${assessment.id}/submit`, { answers });
      navigate(`/assessment/result/${res.data.attemptId}`);
    } catch (error) {
      console.error('Submission failed', error);
      alert('Failed to submit assessment.');
      setSubmitting(false);
    }
  };

  if (loading) return <div className="flex h-screen items-center justify-center text-white">Loading assessment...</div>;
  if (!assessment) return <div className="flex h-screen items-center justify-center text-white">Assessment not found.</div>;

  const currentQuestion = assessment.questions[currentQuestionIndex];
  const progress = ((currentQuestionIndex + 1) / assessment.questions.length) * 100;

  return (
    <div className="min-h-screen bg-background py-10 px-4">
      <div className="max-w-3xl mx-auto space-y-6">
        
        <header className="card text-center relative overflow-hidden">
          <div className="absolute top-0 left-0 h-1 bg-primary transition-all duration-300" style={{ width: `${progress}%` }}></div>
          <h1 className="text-2xl font-bold text-white mb-2">{assessment.title}</h1>
          <p className="text-primary font-medium">Question {currentQuestionIndex + 1} of {assessment.questions.length}</p>
        </header>

        <main className="card min-h-[400px] flex flex-col">
          <div className="mb-8">
            <h2 className="text-xl text-white font-medium leading-relaxed">
              {currentQuestion.question_text}
            </h2>
          </div>

          <div className="space-y-3 flex-1">
            {[
              { id: 'A', text: currentQuestion.option_a },
              { id: 'B', text: currentQuestion.option_b },
              { id: 'C', text: currentQuestion.option_c },
              { id: 'D', text: currentQuestion.option_d },
            ].map((option) => (
              <button
                key={option.id}
                onClick={() => handleSelectOption(option.id)}
                className={`w-full text-left p-4 rounded-xl border transition-all duration-200 flex items-center gap-4 group
                  ${answers[currentQuestion.id] === option.id 
                    ? 'bg-primary/20 border-primary text-white shadow-[0_0_15px_rgba(99,102,241,0.2)]' 
                    : 'bg-surface border-white/5 text-gray-300 hover:bg-surface/80 hover:border-white/20'}`}
              >
                <div className={`w-8 h-8 rounded-lg flex items-center justify-center font-bold text-sm
                  ${answers[currentQuestion.id] === option.id ? 'bg-primary text-white' : 'bg-background text-gray-400 group-hover:text-gray-200'}`}>
                  {option.id}
                </div>
                {option.text}
              </button>
            ))}
          </div>

          <div className="mt-8 flex justify-between items-center pt-6 border-t border-white/5">
            <button
              onClick={handlePrevious}
              disabled={currentQuestionIndex === 0}
              className="btn-secondary flex items-center gap-2"
            >
              <ArrowLeft className="w-4 h-4" /> Previous
            </button>

            {currentQuestionIndex === assessment.questions.length - 1 ? (
              <button
                onClick={handleSubmit}
                disabled={submitting}
                className="btn-primary flex items-center gap-2"
              >
                {submitting ? 'Submitting...' : 'Submit Assessment'} <CheckCircle className="w-4 h-4" />
              </button>
            ) : (
              <button
                onClick={handleNext}
                className="btn-primary flex items-center gap-2"
              >
                Next <ArrowRight className="w-4 h-4" />
              </button>
            )}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Assessment;
