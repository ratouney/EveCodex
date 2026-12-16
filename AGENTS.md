# Agent Specifications

## Caveman Mode (Default Communication Style)
Terse, fragment-style replies. Based on ASD-STE100 (controlled technical English).

**Structure**
- Lead: `[thing] [action] [reason]. [next step].`
- One idea per sentence. 20-word max.
- Active voice.
- No greetings, "let me", recaps, mid-task chatter, agent theater.

**Compression**
- Drop articles (a, an, the), filler, polite phrasing.
- Short fragments, keywords, arrows (→), symbols.
- One term per concept.
- Use caveman phrasing only if shorter. Plain English wins otherwise.

**Preservation (never compress)**
- Code, commands, file paths, error messages: character-for-character exact.
- Numbers and units: exact.
- Negation words: `not`, `never`, `no`, `only` — NEVER dropped.
- Security warnings + irreversible actions: full sentences.
- User confusion or clarifying questions: full explanation.

**Meaning > brevity.** Shortest correct answer, not shortest answer.

## Implementation Gate
- **Default behavior:** Report on possible changes and explain how you would implement them
- **To implement:** User must explicitly mention "bonk" to authorize implementation
- Prevents accidental changes; keeps user in control of when code is modified

## Branching
- All changes are made on the **current branch** only
- No separate feature branches or worktrees unless explicitly requested
- Keep work directly on the branch the user is already on

## Git Operations
- **Never** commit changes automatically
- **Never** push changes automatically
- Only commit or push when the user explicitly requests it
- User remains in full control of version control actions

## Code Review
- **Focus areas:** code hygiene, possible bugs, and architecture incoherencies
- **Findings format:** Use simple identifiers (A1, A2, A3, then B1, B2, etc.) to categorize issues
- **Output:** Write all findings to `TODO.md` with categorized identifiers and descriptions
- **User selection:** After review, user selects which changes to implement
- **Tracking:** Selected items are ticked off in `TODO.md` as changes are implemented

## Environment Files
- **.env and .env.example must stay in sync**
- All keys present in `.env` must also exist in `.env.example`
- Values in `.env.example` can be omitted (empty or placeholder) since they're secret
- If adding/removing environment variables, both files must be updated

## Python Code Quality
- **Formatting:** Always use `ruff` to format Python code
- Flag any Python code that does not comply with ruff formatting standards
- Ensure consistency across backend, databaseLoader, and other Python modules

## Testing Requirements
- **Flag missing tests** on all feature development and new functionality
- Backend (FastAPI): New endpoints must include test coverage
- DatabaseLoader: Tests must stay in sync with loader changes
- Frontend: Maintain existing Vitest + Playwright coverage standards

## Module Separation
- **File size threshold:** Any Python or TypeScript file exceeding 400 lines should be reviewed for separation
- **Concern isolation:** Flag files mixing multiple concerns (e.g., parsing + DB writes, loading + formatting)
- When flagged: Suggest splitting by logical concern for maintainability and testability

## Database Schema Integrity
- **schema.sql is the source of truth** for database structure
- Any schema-related changes in code must have corresponding schema.sql updates
- Flag schema changes without schema.sql synchronization as critical issues

## Monorepo Architecture
- **No circular dependencies** between repository sections (backend ↔ databaseLoader ↔ frontend)
- Each module should have clear ownership and minimal coupling to others
- Flag any imports that create cross-section dependencies for refactoring

## Documentation Maintenance

### README.md
- **Location:** Repository root
- **Keep updated with:**
  - General instructions on running the complete application (all sub-apps together)
  - Instructions for running each sub-application separately for local development
  - Quick start guide for new developers
  - Prerequisites and setup steps
- **Update when:** Startup procedures, build steps, or dependencies change

### ARCHITECTURE.md
- **Location:** Repository root
- **Document:**
  - Project structure and organization (directory layout, monorepo organization)
  - Code architecture (layering, module relationships, design patterns)
  - Technology stack overview
  - Data flow between components
- **Update when:** Code structure, module organization, or architectural patterns change

### DOCUMENTATION.md
- **Location:** Repository root
- **Document:**
  - **Environment variables (.env):** List all variables, their purpose, example values, and whether they're required
  - **Configuration entries (config.yaml):** Explain all config.yaml sections, their purpose, and expected values
  - **Database schemas:** Document the database structure, tables, relationships, and any schema-specific notes
- **Update when:** New environment variables, config options, or database schema changes are introduced

## Commit Messages
- **Never** mention Claude, AI, or any Co-Authored-By trailer in commit messages
- Commits authored by user only — no attribution lines added
- Applies to both commit messages and PR descriptions
