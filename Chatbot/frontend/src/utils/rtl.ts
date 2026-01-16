import { TextDirection } from '../types/chat';

// Hebrew Unicode range: \u0590-\u05FF
// Arabic Unicode range: \u0600-\u06FF
const RTL_REGEX = /[\u0590-\u05FF\u0600-\u06FF]/;

export const detectTextDirection = (text: string): TextDirection => {
  const rtlChars = text.match(/[\u0590-\u05FF\u0600-\u06FF]/g);
  const rtlRatio = rtlChars ? rtlChars.length / text.length : 0;
  
  // If more than 30% of characters are RTL, consider the text RTL
  return rtlRatio > 0.3 ? 'rtl' : 'ltr';
};

export const isRTLLanguage = (text: string): boolean => {
  return RTL_REGEX.test(text);
};

export const getTextDirectionClass = (text: string): string => {
  const direction = detectTextDirection(text);
  return direction === 'rtl' ? 'text-right rtl' : 'text-left ltr';
};

export const getFlexDirectionClass = (text: string): string => {
  const direction = detectTextDirection(text);
  return direction === 'rtl' ? 'flex-row-reverse' : 'flex-row';
};

// Common RTL languages
export const RTL_LANGUAGES = ['he', 'ar', 'fa', 'ur'];

export const isRTLLanguageCode = (langCode: string): boolean => {
  return RTL_LANGUAGES.includes(langCode.toLowerCase());
};
