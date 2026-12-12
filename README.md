# MAEEN AI Contract Analyzer

MAEEN is a bilingual Arabic and English platform for analyzing PDF contracts and asking questions grounded in their text. It uses retrieval-augmented generation (RAG) to find relevant passages and return answers with page references.

## Features

- Create an account, verify an email address, sign in, and manage or delete the account.
- Upload, search, favorite, and delete PDF contracts up to 50 MB.
- Generate summaries, identify obligations and potential risks, and review cited pages.
- Ask questions about an analyzed document and view answers with source passages and conversation history.
- Translate an analysis between Arabic and English and optionally apply a suggested document name.
- Use the MAEEN Assistant for general questions or questions about a selected contract.
- Control consent to send document text and questions to OpenAI, and withdraw it from the account page.
- Switch between Arabic and English and between light and dark themes.

## How it works

1. Register, activate your account with the code sent to your email, and review the AI processing consent.
2. Choose a text-based PDF. MAEEN uploads it, starts analysis, and displays its progress after consent is given.
3. Review the summary, extracted details, and cited findings.
4. Ask questions about the completed document and review the cited passages.

AI-generated findings should be checked against the original document and do not replace professional legal advice.

## Project structure

| Directory | Contents |
| --- | --- |
| `frontend/` | HTML, CSS, and JavaScript interface |
| `backend/` | FastAPI, authentication, contract management, and AI integration |
| `ai_backend/` | PDF extraction, analysis, embeddings, retrieval, and cited answers |
| `supabase/` | Database migrations and schema verification |
| `docs/` | Database, backend, and frontend documentation |

## Local setup

You need Python 3.10 or newer, a Supabase project with the migrations applied, and an OpenAI API key with access to the configured models. Account verification also requires correctly configured Supabase authentication email delivery. OpenAI requests may incur usage charges.

Create a virtual environment and install the backend dependencies from the repository root:

```bash
python -m venv .venv
# Activate .venv using the command for your operating system.
python -m pip install -r backend/requirements.txt
```

Copy `backend/.env.example` to `backend/.env` and configure `SUPABASE_URL`, `SUPABASE_KEY` (service role), `SUPABASE_DB_URL`, `OPENAI_API_KEY`, `CHAT_MODEL`, and `FRONTEND_URL`. Set `EMBEDDING_MODEL` to a model producing 1536-dimensional vectors, such as `text-embedding-3-small`. Set `FRONTEND_URL` to the exact frontend origin, such as `http://localhost:3000`. The backend supplies `SUPABASE_SERVICE_ROLE_KEY` from `SUPABASE_KEY` when it is not set separately.

Keep all keys and database credentials in server-side environment variables. Never commit `.env` files or expose service-role credentials in frontend code.

## General Backend (FastAPI)

The backend lives in `backend/` and provides Supabase authentication, contract upload and management, AI analysis, and cited contract Q&A. Endpoints and setup are in [docs/BACKEND_HANDOFF.md](docs/BACKEND_HANDOFF.md).

Start the API from the repository root:

```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The API is then on `http://127.0.0.1:8000`, with interactive docs at `/docs`.

Run the backend and AI tests from the repository root:

```bash
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend/tests ai_backend/tests -q
```

The backend tests use a fake Supabase client and the AI tests use test doubles for external services.

## Frontend

The frontend lives in `frontend/` (plain HTML, CSS and JavaScript, no build step). It supports English and Arabic, account activation, contract management, analysis results, and per-contract inquiries.

Run it next to the backend:

1. In `backend/.env`, set `FRONTEND_URL` to the exact address the frontend will use, for example `http://localhost:3000`. Separate several addresses with commas, for example the local site and the Netlify site.
2. From the repository root, run `python -m http.server 3000 --directory frontend`, then open `http://localhost:3000`.

The frontend uses `http://127.0.0.1:8000` locally. Hosted sites can set `window.MAEEN_API_URL` before loading `app.js`; otherwise requests use the site's own origin. Design decisions are in [docs/FRONTEND_DESIGN.md](docs/FRONTEND_DESIGN.md).

## Supabase Database — MAEEN

The project uses Supabase as the database, authentication, private PDF storage, and vector-search infrastructure for the AI Contract Analyzer.

Apply and verify the migrations against your configured Supabase project before running the application.

The frontend must not connect directly to PostgreSQL, private Storage operations, OpenAI, or the AI Backend. The intended architecture is:

```text
Frontend
    |
    v
General Backend
    |
    +------> Supabase PostgreSQL
    |
    +------> AI Backend
                |
                +------> Supabase Storage
                +------> pgvector
                +------> OpenAI
```

### Database tables

The Supabase schema contains these application tables:

```text
contracts
analysis_results
document_chunks
chat_history
```

Their ownership is divided as follows:

```text
General Backend
    contracts
    analysis_results
    chat_history

AI Backend
    document_chunks
    embeddings
```

`contracts.user_id` references `auth.users(id)`. Analysis results and document chunks reference their contract with `ON DELETE CASCADE`. `chat_history` uses a composite relationship from `(contract_id, user_id)` to `(contracts.id, contracts.user_id)` so a user cannot associate chat history with another user's contract.

### Contract storage

Uploaded PDF files are stored in a private Supabase Storage bucket:

```text
Bucket: contract-pdfs
Public: false
Allowed MIME type: application/pdf
Max file size: 50 MB
```

The documented object path is:

```text
{user_id}/{contract_id}/contract.pdf
```

The same path must be stored in `contracts.storage_path`. Original PDFs remain stored after AI processing. Storage upload, retrieval, and deletion must be performed by trusted backend services. The service-role key must never be exposed to frontend code.

### Row Level Security

RLS is enabled on all four application tables. Authenticated users can read only their own records:

- Contracts are filtered by `contracts.user_id = auth.uid()`.
- Analysis results are filtered through the owning contract.
- Document chunks are filtered through the owning contract.
- Chat history is filtered by `chat_history.user_id = auth.uid()`.

No authenticated `INSERT`, `UPDATE`, or `DELETE` policies are provided. General Backend and AI Backend server operations use trusted server-side credentials. Anonymous users cannot read protected application rows.

### Vector search

The database enables `pgvector` and currently defines:

```text
Column: document_chunks.embedding
Type: extensions.vector(1536)
Distance metric: cosine distance
Index: HNSW
Operator class: extensions.vector_cosine_ops
m: 16
ef_construction: 64
```

The AI backend validates that embeddings have 1536 dimensions. Configure a compatible embedding model, such as `text-embedding-3-small`.

### Timestamps and indexes

The database automatically updates `updated_at` for:

```text
contracts
analysis_results
```

The migration also creates indexes for user filtering, contract status filtering, contract relationships, chronological chat retrieval, composite chat ownership, and HNSW vector retrieval.

### Database files

The database layer is kept separate from frontend and application logic. The relevant files are:

```text
supabase/migrations/001_initial_schema.sql
supabase/migrations/002_harden_privileges_and_pdf_limit.sql
supabase/migrations/003_pdf_limit_50mb.sql
supabase/tests/verify_schema.sql
scripts/verify-migration.sh
docs/DATABASE_SCHEMA.md
docs/MAEEN_SUPABASE_IMPLEMENTATION_PROMPT.md
docs/MAEEN_DATABASE_REVIEW_REPORT.md
```

The migration creates the schema, constraints, indexes, triggers, RLS policies, pgvector index, and private Storage bucket. The verification SQL checks the schema-level requirements. The migration verification script performs static checks and can run live verification when `DATABASE_URL` and `psql` are available.

### Verification and limitations

The migration verification script checks the schema statically and can run SQL checks against a configured database. See `supabase/tests/verify_schema.sql` and `docs/DATABASE_SCHEMA.md` for the checks and database design.

- PDFs must contain extractable text. OCR for scanned PDFs is not implemented.
- Analysis runs in the API process. A server restart can interrupt an analysis and leave its status as processing. See `backend/recover_stale_analysis.py` for recovery.
- Deleting an account removes its stored contract files before deleting the account and associated database records. If deletion fails partway through, some files may already have been removed and the operation can be retried. Concurrent uploads during deletion require further verification.
- Answers are generated from retrieved passages and can be incorrect. A document cannot establish the current operational status of an external account.

## Database repository

The standalone database repository is available at:

https://github.com/AFZ0X/ai-contract-analyzer-database
