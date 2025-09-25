/**
 * Shared TypeScript interfaces and types for the application
 */

/**
 * Represents a legal citation from the Game of Thrones laws
 */
export interface Citation {
  /** The source law reference (e.g., "Law 7: Theft from Religious Sites") */
  source: string;
  /** The relevant text excerpt from the law */
  text: string;
  /** Relevance score for this citation (0.0 to 1.0), higher is more relevant */
  score?: number;
}

/**
 * Response from the legal query API
 */
export interface QueryResponse {
  /** The original query submitted by the user */
  query: string;
  /** AI-generated response based on the laws */
  response: string;
  /** List of relevant law citations supporting the response */
  citations: Citation[];
}

/**
 * State for managing query operations
 */
export interface QueryState {
  /** Current loading state */
  isLoading: boolean;
  /** Query response data if successful */
  data: QueryResponse | null;
  /** Error message if query failed */
  error: string | null;
}

/**
 * Props for components that display loading states
 */
export interface LoadingProps {
  /** Whether the component is in a loading state */
  isLoading: boolean;
}

/**
 * Common props for styled components
 */
export interface StyledComponentProps {
  /** Optional CSS class name */
  className?: string;
  /** Optional inline styles */
  sx?: Record<string, any>;
}

/**
 * Represents a saved search in history
 */
export interface SearchHistory {
  /** Unique identifier for the search */
  id: string;
  /** The original query */
  query: string;
  /** The response received */
  response: QueryResponse;
  /** Timestamp when the search was performed */
  timestamp: string;
}