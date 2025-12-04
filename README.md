# PostgreSQL Text Search Methods

A comprehensive guide and interactive notebook exploring different text search techniques in PostgreSQL, using a TV show database as an example dataset.

Blog Post: <https://aiven.io/blog/different-ways-to-search-text-in-postgresql>

This project demonstrates four main text search approaches:
- **iLIKE** - Case-insensitive pattern matching
- **TSQuery/TSVector** - Full-text search with stemming and stop-word removal
- **Trigram Search (pg_trgm)** - Similarity-based search for misspellings
- **Vector Search (pgvector)** - Semantic search using embeddings

![infographic of results](./inforgraphic.png)

## Quick Start

### Prerequisites
- PostgreSQL 17+
- Python 3.10+
- uv (Python package and project manager)
- Aiven CLI (for database setup)
- Ollama (for vector embeddings)

### 1. Set Up Aiven PostgreSQL Database

#### Install Aiven CLI
```bash
pip install aiven-client
```

#### Create a Free Tier PostgreSQL Database

1. **Authenticate with Aiven:**
   ```bash
   avn user login
   ```
   Follow the prompts to sign in or create an account.

2. **Create a project (if needed):**
   ```bash
   avn project create --project-name my-search-project
   ```

3. **Create a PostgreSQL service:**
   ```bash
   avn service create \
     --service-name pg-search-types \
     --service-type pg \
     --plan free-1-1gb \
     --cloud do-nyc \
     --project my-search-project
   ```

4. **Wait for the service to be ready:**
   ```bash
   avn service wait --project my-search-project pg-search-types
   ```

5. **Get the connection details:**
  ```bash
  avn service connection-info pg uri pg-search-types
  ```

6. **COPY and save as environment variable DATABASE_URL:**
   ```bash
   export DATABASE_URL="<CONNECTION_STRING"
   ```


### 2. Install Dependencies

Install all project dependencies using uv:

```bash
uv sync
```

This will install all Python dependencies defined in `pyproject.toml`.

### 3. Initialize the Database

Create the initial table and load sample data:

```bash
psql $DATABASE_URL -f init_database.sql
```

This will:
- Create the `tv_shows` table
- Load 25 doctor-themed TV shows with descriptions

### 4. Explore Text Search Methods

Each search method has its own section. Check out the relevant SQL examples and run them:

#### iLIKE Search
```bash
psql $DATABASE_URL -c "SELECT show_name FROM tv_shows WHERE show_name ILIKE '%Doctor%' LIMIT 5;"
```

#### TSQuery/TSVector Full-Text Search
```bash
psql $DATABASE_URL -c "CREATE EXTENSION IF NOT EXISTS pg_trgm; ALTER TABLE tv_shows ADD COLUMN IF NOT EXISTS search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', coalesce(show_name, '') || ' ' || coalesce(description, ''))) STORED; CREATE INDEX IF NOT EXISTS search_idx ON tv_shows USING GIN(search_vector);"

psql $DATABASE_URL -c "SELECT show_name FROM tv_shows, to_tsquery('english', 'doctor & time') query WHERE search_vector @@ query ORDER BY ts_rank(search_vector, query) DESC LIMIT 5;"
```

#### Trigram Search (pg_trgm)
```bash
psql $DATABASE_URL -c "CREATE EXTENSION IF NOT EXISTS pg_trgm; SELECT show_name FROM tv_shows WHERE description % 'time travel' LIMIT 5;"
```

#### Vector Search (pgvector)

Generate embeddings for all TV shows:
```bash
uv run vector_search.py generate
```

Search for similar shows:
```bash
# Basic search
uv run vector_search.py search "time traveling doctor"

# Limit results
uv run vector_search.py search "medical drama" --limit 10

# Adjust similarity threshold (0.8 to 0.99, default 0.8)
uv run vector_search.py search "medical drama" --rank 0.95
```

## Project Structure

```
.
├── README.md                 # This file
├── init_database.sql         # Schema and sample data
├── sql_examples.py           # Interactive marimo notebook
├── vector_search.py          # CLI for vector embeddings and search
└── .envrc                    # Environment setup (if using direnv)
```

## Resources

- [PostgreSQL Full-Text Search Documentation](https://www.postgresql.org/docs/current/textsearch.html)
- [pg_trgm Documentation](https://www.postgresql.org/docs/current/pgtrgm.html)
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [Aiven Free Tier](https://aiven.io/pricing)
- [Marimo Documentation](https://marimo.io/)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
