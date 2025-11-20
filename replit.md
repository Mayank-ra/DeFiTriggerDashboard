# DeFi Trigger Bot - Governance Dashboard & API Hub

## Overview

A full-stack web application serving as a central dashboard and API backend for a DeFi Trigger Bot system. The application ingests real-time DeFi analytics alerts (liquidation risks, yield arbitrage opportunities, health checks) and enables community-driven governance through a voting mechanism. External systems (AI engines, Telegram bots) integrate via webhooks to push alerts and votes, while the frontend provides live visualization of active triggers and voting states.

The system combines a FastAPI Python backend with a React/Vite frontend, featuring a cyberpunk-inspired dark mode aesthetic optimized for DeFi monitoring and decision-making.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Framework & Build System:**
- React 18 with TypeScript via Vite for fast development and optimized production builds
- Wouter for lightweight client-side routing (no React Router dependency)
- TanStack Query (React Query) for server state management with automatic polling (3-second intervals for live data)

**UI Component System:**
- Shadcn/UI component library (New York style variant) with Radix UI primitives
- Tailwind CSS v4 (via @tailwindcss/vite plugin) for styling with custom design tokens
- Lucide React for iconography
- Custom fonts: Rajdhani (headings), JetBrains Mono (code/metrics), Inter (body text)

**Design Philosophy:**
- Dark mode by default with cyberpunk/DeFi aesthetic
- Green/red color coding for opportunities vs. risks
- Fully responsive mobile-first design
- Real-time countdown timers and live voting visualizations
- Progress bars and animation for dynamic user feedback

**State Management:**
- React Query handles all server state with automatic refetching
- Local component state for UI interactions (voting state, form inputs)
- No global state management library required

**Routing Structure:**
- `/` - Live Feed (active triggers dashboard)
- `/history` - Execution Logs (past triggers and outcomes)
- `/api` - API Hub (documentation for webhook integrations)

### Backend Architecture

**Dual Backend Approach:**
- **Primary Backend:** FastAPI (Python) on port 8000 handling all business logic
- **Proxy Layer:** Express.js (Node/TypeScript) on port 5000 proxying API requests to FastAPI
- Rationale: Leverages Python's data science ecosystem while maintaining Node.js build tooling compatibility

**API Design:**
- RESTful endpoints with CORS enabled for cross-origin requests
- Webhook receivers for external integrations (AI engines, Telegram bots)
- GET endpoints for frontend data consumption

**Core Endpoints:**
- `POST /api/webhook/trigger` - Ingest new alerts from AI Engine
- `POST /api/webhook/vote` - Accept votes from external systems (Telegram, web)
- `GET /api/triggers` - Fetch all triggers (active and historical)
- `GET /api/active-triggers` - Fetch only active triggers for live monitoring

**Data Models (FastAPI/SQLAlchemy):**
- **Triggers:** id, type (RISK/OPPORTUNITY/HEALTH), title, description, status (ACTIVE/EXECUTED/EXPIRED), created_at, expires_at, actions_json
- **Actions:** Embedded as JSON within triggers (id, description, type)
- **Votes:** TriggerID, UserID, Choice (ActionID), Weight (default: 1)

**Business Logic:**
- Automatic expiration handling based on `expires_at` timestamp
- Vote aggregation and percentage calculation
- JSON serialization for flexible action structures

### Data Storage

**Database:**
- SQLite for development/MVP (file-based: `defi_triggers.db`)
- Drizzle ORM configured for PostgreSQL migration path
- Schema defined in `shared/schema.ts` (TypeScript) but currently unused—Python backend uses SQLAlchemy models

**Migration Strategy:**
- Current: SQLAlchemy auto-creates tables on startup
- Planned: Drizzle migrations via `drizzle-kit push` when switching to PostgreSQL
- Database provisioning expected via `DATABASE_URL` environment variable

**Data Patterns:**
- Soft deletes via status transitions (ACTIVE → EXECUTED/EXPIRED)
- Cascade deletes for votes when triggers are removed
- Time-series queries for historical analysis

### External Dependencies

**Third-Party Services:**
- **Neon Database (@neondatabase/serverless):** Serverless PostgreSQL driver for production deployment
- **Replit Infrastructure:** Dev banners, error overlays, cartographer plugin for Replit-hosted development

**Key NPM Packages:**
- `@tanstack/react-query` - Server state management and caching
- `date-fns` - Date formatting and manipulation (countdown timers)
- `drizzle-orm` + `drizzle-zod` - PostgreSQL ORM and schema validation
- `zod` - Runtime type validation
- `wouter` - Lightweight routing
- `vaul` - Drawer/modal primitives
- `cmdk` - Command palette component

**Python Dependencies (FastAPI Backend):**
- `fastapi` - Web framework
- `sqlalchemy` - ORM and database toolkit
- `pydantic` - Request/response validation
- `uvicorn` (implied) - ASGI server

**Build & Development Tools:**
- Vite with React and TypeScript plugins
- ESBuild for server bundling
- Concurrently for running multiple dev processes
- PostCSS with Tailwind and Autoprefixer

**Integration Points:**
- External AI Engine pushes alerts via webhook
- Telegram Bot posts user votes via webhook
- Frontend polls `/api/triggers` every 3 seconds for live updates
- Support for manual web-based voting simulation

**Environment Configuration:**
- `DATABASE_URL` - PostgreSQL connection string (required for production)
- `NODE_ENV` - Development/production mode switching
- Vite dev server on port 5000, FastAPI on port 8000