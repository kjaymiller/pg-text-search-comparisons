import marimo

__generated_with = "0.18.1"
app = marimo.App()

with app.setup:
    # Initialization code that runs before all other cells
    pass


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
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


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 1. iLIKE - Case-Insensitive Pattern Matching
    """)
    return


@app.cell
def _(mo):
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
def _(mo):
    _df = mo.sql(
        f"""
        SELECT * FRO
        """
    )
    return


@app.cell
def _(mo):
    _df = mo.sql(
        f"""
        sql_ilike_1 = \"""
        -- Basic iLIKE search: Find shows with "Grey's" in the name
        SELECT show_name
        FROM tv_shows
        WHERE show_name iLIKE '%Grey''s%';
        \"""
        """
    )
    return


@app.cell
def _(get_connection, mo, sql_ilike_1):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_ilike_1)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            mo.md(f"""
            **Result:** {len(_results)} row(s)
            ```
            {chr(10).join(f"{row[0]}" for row in _results)}
            ```
            """)
        else:
            mo.md("**Result:** No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
    sql_ilike_2 = """
    -- iLIKE does NOT handle misspellings well
    SELECT show_name
    FROM tv_shows
    WHERE show_name iLIKE 'Gray''s Anatomy';  -- Note the misspelling
    """
    return (sql_ilike_2,)


@app.cell
def _(get_connection, mo, sql_ilike_2):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_ilike_2)
            _results = _cur.fetchall()
        _conn.close()
        mo.md(f"**Result:** Found {len(_results)} row(s) - Note: Misspelling 'Gray' returns 0 results!")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
    sql_ilike_3 = """
    -- Chain multiple iLIKE conditions with OR
    SELECT show_name, description
    FROM tv_shows
    WHERE show_name iLIKE '%Doc%' OR description iLIKE '%Dr%'
    LIMIT 3;
    """
    return (sql_ilike_3,)


@app.cell
def _(get_connection, mo, sql_ilike_3):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_ilike_3)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            _output = "| Show Name | Description |\n|---|---|\n"
            for _show_name, _desc in _results:
                _desc_preview = _desc[:80] + "..." if _desc and len(_desc) > 80 else _desc
                _output += f"| {_show_name} | {_desc_preview} |\n"
            mo.md(_output)
        else:
            mo.md("No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 2. TSQuery/TSVector - Full-Text Search
    """)
    return


@app.cell
def _(mo):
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
def _():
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
    return (sql_setup_fts,)


@app.cell
def _(mo):
    mo.md("""
    **Run setup query first** (only needed once):
    """)
    return


@app.cell
def _(get_connection, mo, sql_setup_fts):
    setup_btn = mo.ui.button(label="Run FTS Setup", on_click=lambda _: True)
    mo.md(f"{setup_btn}")

    if setup_btn.value:
        try:
            _conn = get_connection()
            with _conn.cursor() as _cur:
                # Check if column already exists
                _cur.execute("""
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name='tv_shows' AND column_name='search_vector'
                """)
                if not _cur.fetchone():
                    _cur.execute(sql_setup_fts)
                    _conn.commit()
                    mo.md("✓ Full-text search setup complete!")
                else:
                    mo.md("✓ Full-text search already set up")
            _conn.close()
        except Exception as e:
            mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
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
    return (sql_fts_1,)


@app.cell
def _(get_connection, mo, sql_fts_1):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_fts_1)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            _output = "| Show Name | Relevance | Excerpt |\n|---|---|---|\n"
            for _show_name, _relevance, _excerpt in _results:
                _output += f"| {_show_name} | {_relevance:.4f} | {_excerpt[:60]}... |\n"
            mo.md(_output)
        else:
            mo.md("No results found (check if search_vector is set up)")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
    sql_fts_2 = r"""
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
    return (sql_fts_2,)


@app.cell
def _(get_connection, mo, sql_fts_2):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_fts_2)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            mo.md(f"**Result:** Found {len(_results)} show(s) with 'personal relationships'")
        else:
            mo.md("**Result:** No results found for exact phrase")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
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
    return (sql_fts_3,)


@app.cell
def _(get_connection, mo, sql_fts_3):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_fts_3)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            _output = "| Show Name | Relevance |\n|---|---|\n"
            for _show_name, _relevance, _ in _results:
                _output += f"| {_show_name} | {_relevance:.4f} |\n"
            mo.md(_output)
        else:
            mo.md("No results found")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 3. Trigram Search - Similarity-Based Search
    """)
    return


@app.cell
def _(mo):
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
def _():
    sql_setup_trigram = """
    -- Create the pg_trgm extension for trigram-based text search
    CREATE EXTENSION IF NOT EXISTS pg_trgm;
    """
    return (sql_setup_trigram,)


@app.cell
def _(get_connection, mo, sql_setup_trigram):
    setup_trigram_btn = mo.ui.button(label="Setup Trigram Extension", on_click=lambda _: True)
    mo.md(f"{setup_trigram_btn}")

    if setup_trigram_btn.value:
        try:
            _conn = get_connection()
            with _conn.cursor() as _cur:
                _cur.execute(sql_setup_trigram)
                _conn.commit()
            _conn.close()
            mo.md("✓ Trigram extension set up!")
        except Exception as e:
            if "already exists" in str(e):
                mo.md("✓ Trigram extension already exists")
            else:
                mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
    sql_trigram_1 = r"""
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
    return (sql_trigram_1,)


@app.cell
def _(get_connection, mo, sql_trigram_1):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_trigram_1)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            _output = "| Word | Word Similarity | Strict Similarity |\n|---|---|---|\n"
            for _word, _word_sim, _strict_sim in _results:
                _output += f"| {_word} | {_word_sim:.4f} | {_strict_sim:.4f} |\n"
            mo.md("Search for 'docter' (misspelling):\n" + _output)
        else:
            mo.md("No results found (check if pg_trgm extension is set up)")
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 4. Vector Search - Semantic Search
    """)
    return


@app.cell
def _(mo):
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
def _():
    sql_setup_vector = """
    -- Create the pgvector extension for semantic/vector search
    CREATE EXTENSION IF NOT EXISTS vector;

    -- Add an embedding column to store 768-dimensional vectors
    ALTER TABLE tv_shows ADD COLUMN embedding vector(768);
    """
    return


@app.cell
def _(get_connection, mo):
    setup_vector_btn = mo.ui.button(label="Setup Vector Extension", on_click=lambda _: True)
    mo.md(f"{setup_vector_btn}")

    if setup_vector_btn.value:
        try:
            _conn = get_connection()
            with _conn.cursor() as _cur:
                # Check if extension exists, create if not
                _cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")

                # Check if embedding column exists
                _cur.execute("""
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name='tv_shows' AND column_name='embedding'
                """)
                if not _cur.fetchone():
                    _cur.execute("ALTER TABLE tv_shows ADD COLUMN embedding vector(768);")

                _conn.commit()
            _conn.close()
            mo.md("✓ Vector search setup complete!")
        except Exception as e:
            if "already exists" in str(e):
                mo.md("✓ Vector extension and column already exist")
            else:
                mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell
def _():
    sql_vector_verify = """
    -- Verify that embeddings exist
    SELECT show_name,
           CASE WHEN embedding IS NOT NULL THEN 'Generated' ELSE 'Pending' END as status,
           COUNT(*) as count
    FROM tv_shows
    GROUP BY status
    ORDER BY status DESC;
    """
    return (sql_vector_verify,)


@app.cell
def _(get_connection, mo, sql_vector_verify):
    try:
        _conn = get_connection()
        with _conn.cursor() as _cur:
            _cur.execute(sql_vector_verify)
            _results = _cur.fetchall()
        _conn.close()

        if _results:
            _output = "| Status | Count |\n|---|---|\n"
            for _status, _count in _results:
                _output += f"| {_status} | {_count} |\n"
            mo.md("Embedding Status:\n" + _output)
    except Exception as e:
        mo.md(f"⚠️ **Error:** {str(e)}")
    return


@app.cell(hide_code=True)
def _(mo):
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
def _(mo):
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
