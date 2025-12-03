#!/usr/bin/env python3
"""
Generate embeddings for TV shows using OpenGemma and store in PostgreSQL.
"""

import os
import sys
from typing import Optional
import psycopg
from psycopg import sql
import ollama
import typer

app = typer.Typer()


def get_db_connection():
    """Create and return a database connection."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set")
    return psycopg.connect(database_url)


def ensure_ollama_model():
    """Ensure the OpenGemma embedding model is available."""
    model_name = (
        "nomic-embed-text"  # Default embedding model, compatible with OpenGemma
    )
    try:
        # Check if model exists, if not pull it
        ollama.pull(model_name)
        print(f"✓ Model '{model_name}' is ready")
        return model_name
    except Exception as e:
        print(f"Error ensuring model: {e}", file=sys.stderr)
        raise


def generate_embedding(text: str, model_name: str) -> Optional[list[float]]:
    """Generate embedding for the given text using Ollama."""
    try:
        response = ollama.embed(model=model_name, input=text)
        return response.get("embeddings", [[]])[0]
    except Exception as e:
        print(f"Error generating embedding: {e}", file=sys.stderr)
        return None


@app.command()
def generate(
    limit: Optional[int] = typer.Option(
        None, "--limit", "-l", help="Limit number of shows to process"
    ),
):
    """Generate embeddings for TV shows and store them in the database."""
    model_name = ensure_ollama_model()

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # Fetch all TV shows that don't have embeddings yet
        query = """
            SELECT id, show_name, description
            FROM tv_shows
            WHERE embedding IS NULL
            ORDER BY id
        """
        if limit:
            query += f" LIMIT {limit}"

        cur.execute(query)
        shows = cur.fetchall()

        if not shows:
            print("All TV shows already have embeddings!")
            return

        print(f"Processing {len(shows)} TV shows...")

        for idx, (show_id, title, description) in enumerate(shows, 1):
            # Create embedding text: TITLE DESCRIPTION
            text_to_embed = f"{title} {description or ''}"

            # Generate embedding
            embedding = generate_embedding(text_to_embed, model_name)

            if embedding:
                # Update the database with the embedding
                cur.execute(
                    sql.SQL("UPDATE tv_shows SET embedding = %s WHERE id = %s"),
                    (embedding, show_id),
                )
                print(f"[{idx}/{len(shows)}] ✓ {title}")
            else:
                print(f"[{idx}/{len(shows)}] ✗ {title} (embedding generation failed)")

        # Commit all changes
        conn.commit()
        print(f"\n✓ Successfully processed {len(shows)} TV shows")

    except Exception as e:
        conn.rollback()
        print(f"Error processing TV shows: {e}", file=sys.stderr)
        raise
    finally:
        cur.close()
        conn.close()


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query to find similar TV shows"),
    limit: int = typer.Option(5, "--limit", "-l", help="Number of results to return"),
    rank: float = 0.8,
):
    """Search for TV shows similar to a query using embeddings."""
    model_name = ensure_ollama_model()

    # Generate embedding for the search query
    embedding = generate_embedding(query, model_name)

    if not embedding:
        print("Failed to generate embedding for search query", file=sys.stderr)
        sys.exit(1)

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        # Search for similar shows using vector similarity
        cur.execute(
            "SELECT id, show_name, description, embedding <-> %s::vector as distance "
            "FROM tv_shows WHERE embedding IS NOT NULL AND (embedding <-> %s::vector) < %s "
            "ORDER BY embedding <-> %s::vector "
            "LIMIT %s",
            (embedding, embedding, rank, limit),
        )

        results = cur.fetchall()

        if not results:
            print("No results found")
            return

        print(f"\n📺 Top {len(results)} similar shows for: '{query}'\n")
        for idx, (show_id, title, description, distance) in enumerate(results, 1):
            similarity = 1 - (distance / 2)  # Normalize distance to similarity
            print(f"{idx}. {title} (similarity: {similarity:.2%})")
            if description:
                print(f"   {description[:100]}...")
            print()

    except Exception as e:
        print(f"Error searching: {e}", file=sys.stderr)
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    app()
