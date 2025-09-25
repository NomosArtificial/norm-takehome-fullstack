/**
 * Example queries to help users get started with the legal search
 * These demonstrate different types of legal questions the system can answer
 * Based on actual laws from the Game of Thrones legal documents
 */

export const ALL_EXAMPLE_QUERIES = [
  'What happens if someone steals from the Sept?',
  'What are the inheritance laws for widows?',
  'How do trials by combat work?',
  'Can women join the Night\'s Watch?',
  'What is the punishment for slavery in the Seven Kingdoms?',
  'How are disputes between great houses resolved?',
  'What happens to a baker who adulterates flour?',
  'Can holy men carry weapons?',
  'What are the punishments for poaching?',
] as const;

/**
 * Get a random selection of example queries
 * @param count Number of queries to return (default: 3)
 * @returns Array of randomly selected example queries
 */
export function getRandomExampleQueries(count: number = 3): string[] {
  const shuffled = [...ALL_EXAMPLE_QUERIES].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, shuffled.length));
}

export const PLACEHOLDER_TEXT = 'Ask about Westeros laws...';

export const SEARCH_LABELS = {
  searching: 'Searching...',
  search: 'Search',
  tryAsking: 'Try asking:',
  yourQuestion: 'Your Question:',
  answer: 'Answer:',
  sources: 'Sources',
} as const;