import marimo

__generated_with = "0.10.12"
app = marimo.App()


@app.cell
def __():
    import marimo as mo
    return mo,


@app.cell(hide_code=True)
def __(mo):
    mo.md("""
    # PostgreSQL Text Search Methods

    Exploration of different text search techniques using a TV show database.
    This notebook demonstrates:
    - **iLIKE** - Case-insensitive pattern matching
    - **TSQuery/TSVector** - Full-text search with stemming
    - **Trigram Search** - Similarity-based search for misspellings
    - **Vector Search** - Semantic search using embeddings
    """)
    return


@app.cell
def __():
    import psycopg
    import os

    def get_connection():
        """Get database connection from DATABASE_URL"""
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise ValueError("DATABASE_URL environment variable not set")
        return psycopg.connect(database_url)

    return get_connection,


@app.cell(hide_code=True)
def __(mo):
    mo.md("## 1. iLIKE - Case-Insensitive Pattern Matching")
    return


@app.cell
def __(mo):
    mo.md("""
    **iLIKE** is the case-insensitive version of LIKE. It's simple, fast, and great for exact matches or known patterns.

    **Pros:**
    - Fast execution
    - Handles capitalization differences
    - Works with partial matches using `%` wildcard

    **Cons:**
    - Does NOT handle misspellings
    - Does NOT handle singular/plural variations
    - Does NOT understand word semantics
    """)
    return


@app.cell
def __():
    sql_ilike_1 = """
    -- Basic iLIKE search: Find shows with "Grey's" in the name
    SELECT show_name
    FROM tv_shows
    WHERE show_name iLIKE '%Grey''s%';
    """
    return sql_ilike_1,


@app.cell
def __(mo, get_connection, sql_ilike_1):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_ilike_1)
            results = cur.fetchall()
        conn.close()

        if results:
            mo.md(f"""
            **Result:** {len(results)} row(s)
            ```
            {chr(10).join(f"{row[0]}" for row in results)}
            ```
            """)
        else:
            mo.md("**Result:** No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def __():
    sql_ilike_2 = """
    -- iLIKE does NOT handle misspellings well
    SELECT show_name
    FROM tv_shows
    WHERE show_name iLIKE 'Gray''s Anatomy';  -- Note the misspelling
    """
    return sql_ilike_2,


@app.cell
def __(mo, get_connection, sql_ilike_2):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_ilike_2)
            results = cur.fetchall()
        conn.close()
        mo.md(f"**Result:** Found {len(results)} row(s) - Note: Misspelling 'Gray' returns 0 results!")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def __():
    sql_ilike_3 = """
    -- Chain multiple iLIKE conditions with OR
    SELECT show_name, description
    FROM tv_shows
    WHERE show_name iLIKE '%Doc%' OR description iLIKE '%Dr%'
    LIMIT 3;
    """
    return sql_ilike_3,


@app.cell
def __(mo, get_connection, sql_ilike_3):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_ilike_3)
            results = cur.fetchall()
        conn.close()

        if results:
            output = "| Show Name | Description |\n|---|---|\n"
            for show_name, desc in results:
                desc_preview = desc[:80] + "..." if desc and len(desc) > 80 else desc
                output += f"| {show_name} | {desc_preview} |\n"
            mo.md(output)
        else:
            mo.md("No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def __(mo):
    mo.md("## 2. TSQuery/TSVector - Full-Text Search")
    return


@app.cell
def __(mo):
    mo.md("""
    **TSQuery/TSVector** is PostgreSQL's native full-text search. It:
    - Converts text to normalized word stems
    - Removes common stop words
    - Supports boolean operators (AND, OR, NOT)
    - Can be indexed with GIN for performance

    **Setup Required:**
    """)
    return


@app.cell
def __():
    sql_setup_fts = """
    -- Add a tsvector column that combines show_name and description
    ALTER TABLE tv_shows
    ADD COLUMN search_vector tsvector
    GENERATED ALWAYS AS (
        to_tsvector('english',
            coalesce(show_name, '') || ' ' ||
            coalesce(description, '')
        )
    ) STORED;

    -- Create a GIN index for fast full-text search queries
    CREATE INDEX idx_tv_shows_search ON tv_shows USING GIN(search_vector);
    """
    return sql_setup_fts,


@app.cell
def __(mo):
    mo.md("**Run setup query first** (only needed once):")
    return


@app.cell
def __(mo, get_connection, sql_setup_fts):
    setup_btn = mo.ui.button(label="Run FTS Setup", on_click=lambda _: True)
    mo.md(f"{setup_btn}")

    if setup_btn.value:
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                # Check if column already exists
                cur.execute("""
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name='tv_shows' AND column_name='search_vector'
                """)
                if not cur.fetchone():
                    cur.execute(sql_setup_fts)
                    conn.commit()
                    mo.md("✓ Full-text search setup complete!")
                else:
                    mo.md("✓ Full-text search already set up")
            conn.close()
        except Exception as e:
            mo.md(f"⚠️ **Error:** {str(e)}")
    return setup_btn,


@app.cell
def __():
    sql_fts_1 = """
    -- Search for "relationships" with relevance ranking and highlights
    SELECT show_name,
           ts_rank(search_vector, query) AS relevance,
           ts_headline('english', description, query,
            'MaxWords=20, MinWords=10') AS excerpt
    FROM tv_shows, to_tsquery('english', 'relationships') query
    WHERE search_vector @@ query
    ORDER BY relevance DESC;
    """
    return sql_fts_1,


@app.cell
def __(mo, get_connection, sql_fts_1):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_fts_1)
            results = cur.fetchall()
        conn.close()

        if results:
            output = "| Show Name | Relevance | Excerpt |\n|---|---|---|\n"
            for show_name, relevance, excerpt in results:
                output += f"| {show_name} | {relevance:.4f} | {excerpt[:60]}... |\n"
            mo.md(output)
        else:
            mo.md("No results found (check if search_vector is set up)")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def __():
    sql_fts_2 = """
    -- Search for exact phrase "personal relationships"
    -- Using backslash to match the exact phrase
    SELECT show_name,
           ts_rank(search_vector, query) AS relevance,
           ts_headline('english', description, query,
            'MaxWords=20, MinWords=10') AS excerpt
    FROM tv_shows, to_tsquery('english', 'personal\ relationships') query
    WHERE search_vector @@ query
    ORDER BY relevance DESC;
    """
    return sql_fts_2,


@app.cell
def __(mo, get_connection, sql_fts_2):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_fts_2)
            results = cur.fetchall()
        conn.close()

        if results:
            mo.md(f"**Result:** Found {len(results)} show(s) with 'personal relationships'")
        else:
            mo.md("**Result:** No results found for exact phrase")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def __():
    sql_fts_3 = """
    -- Boolean operators: & (AND), | (OR), ! (NOT)
    -- Find shows with BOTH "personal" AND "relationships"
    SELECT show_name,
           ts_rank(search_vector, query) AS relevance,
           ts_headline('english', description, query,
            'MaxWords=20, MinWords=10') AS excerpt
    FROM tv_shows, to_tsquery('english', 'personal & relationships') query
    WHERE search_vector @@ query
    ORDER BY relevance DESC
    LIMIT 3;
    """
    return sql_fts_3,


@app.cell
def __(mo, get_connection, sql_fts_3):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_fts_3)
            results = cur.fetchall()
        conn.close()

        if results:
            output = "| Show Name | Relevance |\n|---|---|\n"
            for show_name, relevance, _ in results:
                output += f"| {show_name} | {relevance:.4f} |\n"
            mo.md(output)
        else:
            mo.md("No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def __(mo):
    mo.md("## 3. Trigram Search - Similarity-Based Search")
    return


@app.cell
def __(mo):
    mo.md("""
    **Trigram Search** (pg_trgm extension) finds similarity between text based on 3-character sequences.

    **Pros:**
    - Excellent for misspellings
    - Handles word fragments
    - Great for approximate matches

    **Cons:**
    - Character-level matching (no semantic understanding)
    - Can return false positives with low thresholds
    - More memory overhead than iLIKE

    **Setup:**
    """)
    return


@app.cell
def __():
    sql_setup_trigram = """
    -- Create the pg_trgm extension for trigram-based text search
    CREATE EXTENSION IF NOT EXISTS pg_trgm;
    """
    return sql_setup_trigram,


@app.cell
def __(mo, get_connection, sql_setup_trigram):
    setup_trigram_btn = mo.ui.button(label="Setup Trigram Extension", on_click=lambda _: True)
    mo.md(f"{setup_trigram_btn}")

    if setup_trigram_btn.value:
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(sql_setup_trigram)
                conn.commit()
            conn.close()
            mo.md("✓ Trigram extension set up!")
        except Exception as e:
            if "already exists" in str(e):
                mo.md("✓ Trigram extension already exists")
            else:
                mo.md(f"⚠️ **Error:** {str(e)}")
    return setup_trigram_btn,


@app.cell
def __():
    sql_trigram_1 = """
    -- Test trigram similarity with the misspelling "docter"
    WITH search AS (SELECT 'docter' AS term)
    SELECT word,
           word_similarity(word, search.term) AS word_sim,
           strict_word_similarity(word, search.term) AS strict_word_sim
    FROM tv_shows, search, regexp_split_to_table(COALESCE(description, ''), '\s+') AS word
    WHERE word_similarity(word, search.term) > 0.2 OR strict_word_similarity(word, search.term) > 0.2
    ORDER BY strict_word_sim DESC
    LIMIT 15;
    """
    return sql_trigram_1,


@app.cell
def __(mo, get_connection, sql_trigram_1):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_trigram_1)
            results = cur.fetchall()
        conn.close()

        if results:
            output = "| Word | Word Similarity | Strict Similarity |\n|---|---|---|\n"
            for word, word_sim, strict_sim in results:
                output += f"| {word} | {word_sim:.4f} | {strict_sim:.4f} |\n"
            mo.md("Search for 'docter' (misspelling):\n" + output)
        else:
            mo.md("No results found (check if pg_trgm extension is set up)")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def __(mo):
    mo.md("## 4. Vector Search - Semantic Search")
    return


@app.cell
def __(mo):
    mo.md("""
    **Vector Search** converts text to high-dimensional embeddings and finds semantic similarity.

    **Pros:**
    - Understands meaning and context
    - Handles synonyms naturally
    - Great for conceptual queries
    - Works across misspellings and variations

    **Cons:**
    - Requires external embedding generation (Ollama, OpenAI, etc.)
    - More storage (768-dimensional vectors)
    - Slower than keyword search
    - Requires consistent embedding model

    **Setup:**
    """)
    return


@app.cell
def __():
    sql_setup_vector = """
    -- Create the pgvector extension for semantic/vector search
    CREATE EXTENSION IF NOT EXISTS vector;

    -- Add an embedding column to store 768-dimensional vectors
    ALTER TABLE tv_shows ADD COLUMN embedding vector(768);
    """
    return sql_setup_vector,


@app.cell
def __(mo, get_connection, sql_setup_vector):
    setup_vector_btn = mo.ui.button(label="Setup Vector Extension", on_click=lambda _: True)
    mo.md(f"{setup_vector_btn}")

    if setup_vector_btn.value:
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                # Check if extension exists, create if not
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")

                # Check if embedding column exists
                cur.execute("""
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name='tv_shows' AND column_name='embedding'
                """)
                if not cur.fetchone():
                    cur.execute("ALTER TABLE tv_shows ADD COLUMN embedding vector(768);")

                conn.commit()
            conn.close()
            mo.md("✓ Vector search setup complete!")
        except Exception as e:
            if "already exists" in str(e):
                mo.md("✓ Vector extension and column already exist")
            else:
                mo.md(f"⚠️ **Error:** {str(e)}")
    return setup_vector_btn,


@app.cell
def __():
    sql_vector_verify = """
    -- Verify that embeddings exist
    SELECT show_name,
           CASE WHEN embedding IS NOT NULL THEN 'Generated' ELSE 'Pending' END as status,
           COUNT(*) as count
    FROM tv_shows
    GROUP BY status
    ORDER BY status DESC;
    """
    return sql_vector_verify,


@app.cell
def __(mo, get_connection, sql_vector_verify):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(sql_vector_verify)
            results = cur.fetchall()
        conn.close()

        if results:
            output = "| Status | Count |\n|---|---|\n"
            for status, count in results:
                output += f"| {status} | {count} |\n"
            mo.md("Embedding Status:\n" + output)
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def __(mo):
    mo.md("""
    ## Generating Embeddings

    Use the Python CLI script to generate embeddings:
    ```bash
    ./vector_search.py generate
    ```

    Then search with:
    ```bash
    ./vector_search.py search "time traveling doctor"
    ```
    """)
    return


@app.cell(hide_code=True)
def __(mo):
    mo.md("""
    ## Comparison Table

    | Method | Exact Match | Misspellings | Fragment | Capitalization | Phrase | Semantic |
    |--------|:-----------:|:------------:|:--------:|:--------------:|:------:|:--------:|
    | iLIKE | ✅ | ❌ | ⚠️ | ✅ | ⚠️ | ❌ |
    | TSQuery | ✅ | ❌ | ⚠️ | ✅ | ⚠️ | ❌ |
    | Trigram | ✅ | ✅ | ✅ | ✅ | ⚠️ | ❌ |
    | Vector | ✅ | ⚠️ | ⚠️ | ✅ | ✅ | ✅ |
    """)
    return


if __name__ == "__main__":
    app.run()
