import React, { useState, useEffect } from 'react';
import { tutorService } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { Bot, Send, X, Sparkles, User, RefreshCw, MessageSquare } from 'lucide-react';

export default function TutorWidget({ lessonId = null }) {
  const { t, language } = useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  // Initialize messages with translated greeting when language loads or changes
  useEffect(() => {
    setMessages([
      {
        sender: 'bot',
        text: t('tutorGreeting'),
        suggestions: [
          t('sugSentenceRules'),
          t('sugPronunciation'),
          t('sugWordExample')
        ]
      }
    ]);
  }, [language]);

  const handleSend = async (textToSend = null) => {
    const queryText = textToSend || input;
    if (!queryText.trim()) return;

    const newMsgs = [...messages, { sender: 'user', text: queryText }];
    setMessages(newMsgs);
    setInput('');
    setLoading(true);

    try {
      const res = await tutorService.askTutor(queryText, lessonId);
      setMessages([
        ...newMsgs,
        {
          sender: 'bot',
          text: res.data.answer,
          suggestions: res.data.suggestions || [],
          source: res.data.source
        }
      ]);
    } catch (err) {
      setMessages([
        ...newMsgs,
        {
          sender: 'bot',
          text: t('tutorConnectionError'),
          suggestions: [t('tryAskingAgain')]
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating Toggle Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 z-50 p-4 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-500 text-white shadow-xl hover:scale-105 active:scale-95 transition-all flex items-center gap-2 group"
        >
          <Bot className="w-6 h-6" />
          <span className="font-semibold hidden sm:inline">{t('askTutorBtn')}</span>
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-300 animate-pulse" />
        </button>
      )}

      {/* Tutor Chat Window */}
      {isOpen && (
        <div className="fixed bottom-6 right-6 z-50 w-96 max-w-[calc(100vw-2rem)] h-[520px] bg-white dark:bg-[#1C1C1F] rounded-2xl shadow-2xl border border-gray-200 dark:border-zinc-800 flex flex-col overflow-hidden animate-in fade-in slide-in-from-bottom-4">
          
          {/* Header */}
          <div className="p-4 bg-gradient-to-r from-emerald-600 to-teal-600 text-white flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-white/20 flex items-center justify-center">
                <Sparkles className="w-4 h-4 text-white" />
              </div>
              <div>
                <h3 className="font-bold text-sm leading-none">{t('tutorTitle')}</h3>
                <p className="text-[11px] text-emerald-100 mt-0.5">{t('tutorSubtitle')}</p>
              </div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="p-1 rounded-lg hover:bg-white/20 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Messages Area */}
          <div className="flex-1 p-4 overflow-y-auto space-y-4 text-sm bg-gray-50/50 dark:bg-zinc-900/30">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`flex gap-2.5 ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {m.sender === 'bot' && (
                  <div className="w-7 h-7 rounded-lg bg-emerald-100 dark:bg-emerald-950 flex items-center justify-center shrink-0">
                    <Bot className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                  </div>
                )}

                <div className={`max-w-[80%] rounded-2xl p-3.5 ${
                  m.sender === 'user'
                    ? 'bg-emerald-600 text-white rounded-br-none'
                    : 'bg-white dark:bg-zinc-800 text-gray-800 dark:text-gray-100 border border-gray-100 dark:border-zinc-700/60 rounded-bl-none shadow-sm'
                }`}>
                  <p className="whitespace-pre-wrap">{m.text}</p>
                  
                  {/* Suggestions */}
                  {m.suggestions && m.suggestions.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {m.suggestions.map((sug, i) => (
                        <button
                          key={i}
                          onClick={() => handleSend(sug)}
                          className="text-[11px] px-2.5 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/60 dark:border-emerald-900/40 text-emerald-700 dark:text-emerald-400 hover:bg-emerald-100 transition-colors"
                        >
                          {sug}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {m.sender === 'user' && (
                  <div className="w-7 h-7 rounded-lg bg-gray-200 dark:bg-zinc-700 flex items-center justify-center shrink-0 text-xs font-bold text-gray-700 dark:text-gray-200">
                    U
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <RefreshCw className="w-3.5 h-3.5 animate-spin text-emerald-600" />
                <span>{t('tutorThinking')}</span>
              </div>
            )}
          </div>

          {/* Input Area */}
          <div className="p-3 bg-white dark:bg-[#1C1C1F] border-t border-gray-200 dark:border-zinc-800 flex items-center gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder={t('askQuestionPlaceholder')}
              className="flex-1 px-3 py-2 text-sm rounded-xl bg-gray-100 dark:bg-zinc-800 border-none focus:ring-2 focus:ring-emerald-500 text-gray-900 dark:text-white"
            />
            <button
              onClick={() => handleSend()}
              disabled={!input.trim() || loading}
              className="p-2 rounded-xl bg-emerald-600 text-white hover:bg-emerald-700 disabled:opacity-50 transition-colors"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>

        </div>
      )}
    </>
  );
}
