import React from 'react';
import { ChevronDown } from 'lucide-react';
import { InteractiveOption } from '../types/chat';
import { getTextDirectionClass } from '../utils/rtl';

interface InteractiveElementsProps {
  options?: InteractiveOption[];
  dropdownOptions?: InteractiveOption[];
  onOptionSelect: (option: InteractiveOption) => void;
  disabled?: boolean;
}

export const InteractiveElements: React.FC<InteractiveElementsProps> = ({
  options,
  dropdownOptions,
  onOptionSelect,
  disabled = false,
}) => {
  const [dropdownOpen, setDropdownOpen] = React.useState(false);

  if (!options && !dropdownOptions) {
    return null;
  }

  return (
    <div className="mt-3 space-y-2">
      {/* Button Options */}
      {options && (
        <div className="flex flex-wrap gap-2">
          {options.map((option) => (
            <button
              key={option.id}
              onClick={() => onOptionSelect(option)}
              disabled={disabled}
              className={`
                px-3 py-2 text-sm rounded-lg border transition-colors
                ${getTextDirectionClass(option.text)}
                ${
                  disabled
                    ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                    : 'bg-white text-primary-600 border-primary-200 hover:bg-primary-50 hover:border-primary-300'
                }
              `}
            >
              {option.text}
            </button>
          ))}
        </div>
      )}

      {/* Dropdown Options */}
      {dropdownOptions && (
        <div className="relative">
          <button
            onClick={() => setDropdownOpen(!dropdownOpen)}
            disabled={disabled}
            className={`
              w-full px-3 py-2 text-sm rounded-lg border bg-white
              flex items-center justify-between transition-colors
              ${
                disabled
                  ? 'text-gray-400 cursor-not-allowed'
                  : 'text-gray-700 border-gray-300 hover:border-primary-300'
              }
            `}
          >
            <span>Select an option...</span>
            <ChevronDown
              className={`w-4 h-4 transition-transform ${
                dropdownOpen ? 'rotate-180' : ''
              }`}
            />
          </button>

          {dropdownOpen && !disabled && (
            <div className="absolute top-full left-0 right-0 mt-1 bg-white border border-gray-300 rounded-lg shadow-lg z-10">
              {dropdownOptions.map((option) => (
                <button
                  key={option.id}
                  onClick={() => {
                    onOptionSelect(option);
                    setDropdownOpen(false);
                  }}
                  className={`
                    w-full px-3 py-2 text-sm text-left hover:bg-primary-50
                    first:rounded-t-lg last:rounded-b-lg transition-colors
                    ${getTextDirectionClass(option.text)}
                  `}
                >
                  {option.text}
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
