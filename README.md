# PostgreSQL Text Search Methods

A comprehensive guide and interactive notebook exploring different text search techniques in PostgreSQL, using a TV show database as an example dataset.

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

#### Using the Interactive Marimo Notebook

```bash
uv run marimo edit sql_examples.py
```

This opens an interactive notebook where you can:
- Run SQL queries directly
- Set up extensions and indexes
- Experiment with different search methods
- See results in real-time

#### Using the Vector Search CLI

The vector search script provides a command-line interface for generating embeddings and searching:

```bash
# Generate embeddings for all TV shows
uv run vector_search.py generate

# Search for similar shows
uv run vector_search.py search "time traveling doctor"

# Limit results
uv run vector_search.py search "medical drama" --limit 10

# Adjust similarity threshold (0.8 to 0.99, default 0.8)
# Higher values return more results, lower values are more strict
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

## Setting Up Extensions

The notebook will guide you through setting up each extension. Alternatively, run them manually:

### Full-Text Search (TSQuery/TSVector)
```sql
-- Already set up automatically in the notebook
-- Creates a generated tsvector column and GIN index
```

### Trigram Search (pg_trgm)
```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

### Vector Search (pgvector)
```sql
CREATE EXTENSION IF NOT EXISTS vector;
ALTER TABLE tv_shows ADD COLUMN embedding vector(768);
```

## Search Comparison

| Method | Exact Match | Misspellings | Word Fragment | Capitalization | Phrase Matching | Semantic Understanding |
|--------|:-----------:|:------------:|:-------------:|:--------------:|:---------------:|:---------------------:|
| **iLIKE** | ✅ | ❌ | ⚠️ | ✅ | ⚠️ | ❌ |
| **TSQuery** | ✅ | ❌ | ⚠️ | ✅ | ⚠️ | ❌ |
| **Trigram** | ✅ | ✅ | ✅ | ✅ | ⚠️ | ❌ |
| **Vector** | ✅ | ⚠️ | ⚠️ | ✅ | ✅ | ✅ |

- **✅** - Excellent support
- **⚠️** - Partial support (may require tuning)
- **❌** - Limited or no support

## Method Details

### iLIKE - Simple Pattern Matching
Best for: Exact matches, known patterns, case-insensitive searches

```sql
SELECT show_name FROM tv_shows WHERE show_name iLIKE '%Doctor%';
```

**Advantages:**
- Fastest method
- No index overhead
- Handles case variations

**Disadvantages:**
- No misspelling tolerance
- No semantic understanding
- Pattern-dependent

### TSQuery/TSVector - Full-Text Search
Best for: Long documents, phrase matching, stemming-aware search

```sql
SELECT show_name FROM tv_shows, to_tsquery('english', 'doctor & relationships') query
WHERE search_vector @@ query
ORDER BY ts_rank(search_vector, query) DESC;
```

**Advantages:**
- Stems words (doctor → doct)
- Removes stop words
- Boolean operators (AND, OR, NOT)
- Indexed search (fast)

**Disadvantages:**
- Language-specific stemming
- No misspelling handling
- Phrase matching requires exact phrasing

### Trigram Search - Similarity Matching
Best for: Typo tolerance, approximate matching, spell-check-like behavior

```sql
SELECT word FROM tv_shows, regexp_split_to_table(description, '\s+') AS word
WHERE word_similarity(word, 'docter') > 0.5
ORDER BY word_similarity(word, 'docter') DESC;
```

**Advantages:**
- Excellent for misspellings
- Works with fragments
- No language dependency

**Disadvantages:**
- Character-level only (no semantics)
- Can be slow without indexes
- May return false positives

### Vector Search - Semantic Search
Best for: Conceptual queries, synonyms, intent-based search

```bash
./vector_search.py search "a time traveling doctor who goes on adventures"
```

**Advantages:**
- Understands meaning
- Handles synonyms naturally
- Context-aware results
- Works across variations

**Disadvantages:**
- Requires embedding generation
- Slower than keyword search
- More storage required
- External dependency (Ollama)

## Environment Variables

Set these for the scripts:

```bash
export DATABASE_URL="postgresql://user:password@host:port/database?sslmode=require"
```

The CLI scripts will use this to connect to your Aiven PostgreSQL database.

## Aiven Free Tier Details

- **Duration:** 30 days free
- **Plan:** Hobbyist (1 CPU, 1GB RAM)
- **Storage:** 5GB included
- **Backups:** Daily for 3 days

### Extending Your Free Trial

After 30 days, you can:
1. Upgrade to a paid plan
2. Pause the service
3. Delete and recreate (resets the timer)

To check your service status:
```bash
avn service list --project my-search-project
```

## Troubleshooting

### Connection Issues
```bash
# Test your DATABASE_URL
psql $DATABASE_URL -c "SELECT 1"
```

### Extensions Not Found
Ensure your PostgreSQL service has the required extensions:
```sql
SELECT * FROM pg_available_extensions WHERE name IN ('pg_trgm', 'vector', 'pg_stat_statements');
```

### Ollama Not Found
Make sure Ollama is running before using vector search:
```bash
ollama serve
```

In another terminal:
```bash
uv run vector_search.py generate
```

## Resources

- [PostgreSQL Full-Text Search Documentation](https://www.postgresql.org/docs/current/textsearch.html)
- [pg_trgm Documentation](https://www.postgresql.org/docs/current/pgtrgm.html)
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [Aiven Free Tier](https://aiven.io/pricing)
- [Marimo Documentation](https://marimo.io/)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
