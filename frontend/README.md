# Legal Query Frontend

A modern web application for querying Game of Thrones legal documents using AI-powered search.

## Tech Stack

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Chakra UI v2** - Component library
- **Tailwind CSS** - Utility-first styling
- **Redux Toolkit** - State management
- **PNPM** - Package manager

## Getting Started

### Prerequisites

- Node.js 18+
- PNPM (`npm install -g pnpm`)

### Installation

```bash
# Install dependencies
pnpm install
```

### Development

```bash
# Start development server
pnpm dev
```

Visit [http://localhost:3000](http://localhost:3000)

### Production

```bash
# Build for production
pnpm build

# Start production server
pnpm start
```

## Scripts

- `pnpm dev` - Start development server
- `pnpm build` - Build for production
- `pnpm start` - Start production server
- `pnpm lint` - Run ESLint
- `pnpm format` - Format code with Prettier
- `pnpm format:check` - Check code formatting

## Project Structure

```
frontend/
├── app/              # Next.js App Router pages
│   ├── page.tsx      # Home/Query page
│   ├── history/      # Search history page
│   └── layout.tsx    # Root layout
├── components/       # Reusable React components
│   ├── citations/    # Citation display components
│   ├── common/       # Shared UI components
│   ├── history/      # History page components
│   ├── query/        # Query input components
│   └── response/     # Response display components
├── hooks/            # Custom React hooks
├── services/         # API service layer
├── store/            # Redux store configuration
├── types/            # TypeScript type definitions
└── utils/            # Utility functions
```

## Features

- **AI-Powered Search** - Query legal documents using natural language
- **Citation Tracking** - View source citations for AI responses
- **Search History** - Track and revisit previous queries
- **Responsive Design** - Works on desktop and mobile devices

## Environment Variables

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:80
```

## Backend Integration

This frontend connects to a FastAPI backend. Ensure the backend is running at `http://localhost:80` or update the API URL accordingly.