/**
 * API service for communicating with the backend legal query system
 */

import { QueryResponse } from '@/types';

// Backend API URL - can be configured via environment variable
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Queries the legal document API with a natural language question
 * @param query - The legal question to search for
 * @returns Promise with query response containing answer and citations
 * @throws Error if the API request fails
 */
export async function queryLaws(query: string): Promise<QueryResponse> {
  const response = await fetch(`${API_URL}/query?q=${encodeURIComponent(query)}`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || `Query failed with status ${response.status}`);
  }

  return response.json();
}