import { useState, useEffect } from 'react';
import axios from 'axios';

export const LANGUAGES = {
  en: 'English', hi: 'Hindi', kn: 'Kannada', ta: 'Tamil',
  te: 'Telugu', ml: 'Malayalam', bn: 'Bengali', mr: 'Marathi',
  gu: 'Gujarati', pa: 'Punjabi', or: 'Odia', ur: 'Urdu',
};

export function useTranslatedData(data, lang) {
  const [result, setResult] = useState({ lang: 'en', titles: {} });
  const [translating, setTranslating] = useState(false);

  useEffect(() => {
    if (lang === 'en') return;
    let cancelled = false;
    setTranslating(true);
    axios
      .get('http://127.0.0.1:5000/api/translate/titles', { params: { lang } })
      .then(res => { if (!cancelled) setResult({ lang, titles: res.data }); })
      .catch(err => console.error('Translation error:', err))
      .finally(() => { if (!cancelled) setTranslating(false); });
    return () => { cancelled = true; };
  }, [lang, data.length]);

  // Only use titles that belong to the language currently selected
  const titles = result.lang === lang ? result.titles : {};
  const translated = lang === 'en'
    ? data
    : data.map(p => ({ ...p, title: titles[p.id] || p.title }));

  return { translated, translating };
}