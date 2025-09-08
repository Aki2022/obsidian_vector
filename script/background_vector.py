#!/usr/bin/env python3

"""Simplified multil        # Multilingual model for better Japanese support
self.model_name = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-large")
self.embedding_dim = int(os.getenv("EMBEDDING_DIM", "1024"))

# Search defaults
self.default_min_score = float(os.getenv("VECTOR_MIN_SCORE", "0.6"))
self.default_max_results = int(os.getenv("VECTOR_MAX_RESULTS", "50"))

# Storage paths - configurable via environment
self.vector_dir = self.script_dir / "vector"
self.vector_dir.mkdir(exist_ok=True)

# Use environment setting for DB path, fallback to default
qdrant_path = os.getenv("QDRANT_PATH", "./script/vector/vectors.db")
if qdrant_path.startswith("./"):
    self.db_path = self.obsidian_root / qdrant_path[2:]
else:
    self.db_path = Path(qdrant_path)

self.cache_file = self.vector_dir / "cache.json"
self.collection_name = os.getenv("COLLECTION_NAME", "obsidian_docs")

# Optimized chunking settings for Japanese academic content
self.chunk_size = int(os.getenv("CHUNK_SIZE", "750"))  # Increased for better context preservation
self.overlap_size = 150  # 20% overlap for better semantic continuity
self.batch_size = int(os.getenv("BATCH_SIZE", "6"))  # Reduced for 1.3GB model stabilityh system for Obsidian.
"""

import argparse
import json
import hashlib
import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

# Check for dependencies
try:
    from sentence_transformers import SentenceTransformer
    from qdrant_client import QdrantClient
    from qdrant_client.models import (
        VectorParams,
        Distance,
        PointStruct,
        Filter,
        FieldCondition,
        MatchValue,
    )
except ImportError as e:
    print(f"❌ Missing dependencies: {e}")
    print("Install with: pip install sentence-transformers qdrant-client")
    sys.exit(1)


class SimpleConfig:
    """Simplified configuration - everything in script/ directory."""

    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.obsidian_root = self.script_dir.parent

        # Load environment variables from .env file
        self._load_env()

        # Directories to search - all markdown files in repository
        self.search_dirs = None  # Search entire repository

        # Multilingual model for better Japanese support
        self.model_name = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-large")
        self.embedding_dim = int(os.getenv("EMBEDDING_DIM", "1024"))

        # Search defaults
        self.default_min_score = float(os.getenv("VECTOR_MIN_SCORE", "0.6"))
        self.default_max_results = int(os.getenv("VECTOR_MAX_RESULTS", "50"))

        # Storage paths - configurable via environment
        self.vector_dir = self.script_dir / "vector"
        self.vector_dir.mkdir(exist_ok=True)

        # Use environment setting for DB path, fallback to default
        qdrant_path = os.getenv("QDRANT_PATH", "./script/vector/vectors.db")
        if qdrant_path.startswith("./"):
            self.db_path = self.obsidian_root / qdrant_path[2:]
        else:
            self.db_path = Path(qdrant_path)

        self.cache_file = self.vector_dir / "cache.json"
        self.collection_name = os.getenv("COLLECTION_NAME", "obsidian_docs")

        # Optimized chunking settings for Japanese academic content
        self.chunk_size = int(
            os.getenv("CHUNK_SIZE", "750")
        )  # Increased for better context preservation
        self.overlap_size = 150  # 20% overlap for better semantic continuity
        self.batch_size = int(
            os.getenv("BATCH_SIZE", "6")
        )  # Reduced for 1.3GB model stability

    def _load_env(self):
        """Load environment variables from .env file."""
        env_file = self.obsidian_root / ".env"
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip("\"'")
                        if value:  # Only set non-empty values
                            os.environ[key] = value


class VectorSystem:
    """Unified system for vectorization and search."""

    def __init__(self):
        self.config = SimpleConfig()
        self.client = self._init_client()
        self.model = self._load_model()
        self._ensure_collection()

    def _init_client(self) -> QdrantClient:
        """Initialize Qdrant client with lock handling."""
        import time

        max_retries = 3
        for attempt in range(max_retries):
            try:
                return QdrantClient(path=str(self.config.db_path))
            except Exception as e:
                if "already accessed" in str(e) and attempt < max_retries - 1:
                    print(
                        f"⚠️ Database locked, retrying in 2 seconds... (attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(2)

                    # Simple retry without lock file manipulation
                    # Database libraries handle their own locking internally
                else:
                    raise e

    def _load_model(self) -> SentenceTransformer:
        """Load multilingual model."""
        print(f"Loading {self.config.model_name}...")
        return SentenceTransformer(self.config.model_name)

    def _ensure_collection(self):
        """Create collection if needed."""
        try:
            self.client.get_collection(self.config.collection_name)
        except:
            self.client.create_collection(
                collection_name=self.config.collection_name,
                vectors_config=VectorParams(
                    size=self.config.embedding_dim, distance=Distance.COSINE
                ),
            )
            print("✅ Created vector collection")

    def _get_files(self) -> List[Path]:
        """Get all markdown files in repository, excluding system directories."""
        all_files = list(self.config.obsidian_root.glob("**/*.md"))

        # System directories to exclude
        excluded_dirs = {
            ".venv",
            ".git",
            ".obsidian",
            ".github",
            ".claude",
            ".DS_Store",
        }

        filtered_files = []
        for file_path in all_files:
            # Check if any part of the path contains excluded directories
            if not any(part in excluded_dirs for part in file_path.parts):
                # Ensure file is actually within repository (防止 symlink escapes)
                try:
                    file_path.resolve().relative_to(self.config.obsidian_root.resolve())
                    filtered_files.append(file_path)
                except ValueError:
                    # File is outside repository, skip
                    continue

        return filtered_files

    def _file_hash(self, file_path: Path) -> str:
        """Calculate file hash."""
        return hashlib.sha256(file_path.read_bytes()).hexdigest()

    def _load_cache(self) -> Dict:
        """Load processing cache."""
        if self.config.cache_file.exists():
            return json.loads(self.config.cache_file.read_text(encoding="utf-8"))
        return {}

    def _save_cache(self, cache: Dict):
        """Save processing cache."""
        self.config.cache_file.write_text(
            json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def _chunk_text(self, text: str) -> List[str]:
        """Optimized chunking for Japanese academic content."""
        # Handle frontmatter
        parts = text.split("---", 2)
        if len(parts) >= 3:
            content = parts[2].strip()
        else:
            content = text.strip()

        if not content:
            return []

        # Use extracted paragraph splitting method
        paragraphs = self._split_by_paragraphs(content)

        chunks = []
        current_chunk = []
        current_length = 0

        for paragraph in paragraphs:
            paragraph_length = len(paragraph)

            # If paragraph is too long, split by sentences
            if paragraph_length > self.config.chunk_size:
                # Use extracted sentence splitting method
                sentences = self._split_by_sentences(paragraph)

                for sentence in sentences:
                    sentence_length = len(sentence)

                    if (
                        current_length + sentence_length > self.config.chunk_size
                        and current_chunk
                    ):
                        chunks.append("\n\n".join(current_chunk))
                        # Keep 20% overlap
                        overlap_size = max(1, len(current_chunk) // 5)
                        current_chunk = current_chunk[-overlap_size:]
                        current_length = sum(len(c) for c in current_chunk)

                    current_chunk.append(sentence)
                    current_length += sentence_length
            else:
                # Handle paragraph as unit
                if (
                    current_length + paragraph_length > self.config.chunk_size
                    and current_chunk
                ):
                    chunks.append("\n\n".join(current_chunk))
                    # Keep 20% overlap
                    overlap_size = max(1, len(current_chunk) // 5)
                    current_chunk = current_chunk[-overlap_size:]
                    current_length = sum(len(c) for c in current_chunk)

                current_chunk.append(paragraph)
                current_length += paragraph_length

        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        return [chunk for chunk in chunks if chunk.strip() and len(chunk.strip()) > 50]

    def _split_by_paragraphs(self, content: str) -> List[str]:
        """段落分割ロジック"""
        import re
        paragraphs = re.split(r"\n\s*\n", content)
        return [p.strip() for p in paragraphs if p.strip()]

    def _split_by_sentences(self, paragraph: str) -> List[str]:
        """文分割ロジック"""
        import re
        sentences = re.split(r"[。！？\.!?]", paragraph)
        return [s.strip() for s in sentences if s.strip()]

    def _get_category(self, file_path: Path) -> str:
        """Determine file category from path structure automatically."""
        # Get the immediate parent directory name
        parent_dir = file_path.parent.name

        # If file is in root, return "root"
        if parent_dir == self.config.obsidian_root.name:
            return "root"

        # Return the parent directory name as category
        return parent_dir

    def _process_file(self, file_path: Path) -> List[Dict]:
        """Process a single file with improved error handling."""
        try:
            # Check file size (skip very large files)
            file_size = file_path.stat().st_size
            if file_size > 10 * 1024 * 1024:  # 10MB limit
                print(
                    f"⚠️  Skipping large file: {file_path.name} ({file_size / 1024 / 1024:.1f}MB)"
                )
                return []

            content = file_path.read_text(encoding="utf-8")

            # Skip empty files
            if not content.strip():
                return []

            chunks = self._chunk_text(content)

            if not chunks:
                return []

            documents = []
            for i, chunk in enumerate(chunks):
                # Ensure chunk is not too short
                if len(chunk.strip()) < 20:
                    continue

                doc = {
                    "id": f"{file_path.stem}_{i}",
                    "content": chunk,
                    "file_path": str(file_path),
                    "file_hash": self._file_hash(file_path),
                    "category": self._get_category(file_path),
                    "chunk_index": i,
                    "title": file_path.stem,
                    "last_modified": file_path.stat().st_mtime,
                }
                documents.append(doc)

            return documents

        except UnicodeDecodeError:
            print(f"⚠️  Encoding error: {file_path.name} (skipping)")
            return []
        except Exception as e:
            print(f"❌ Error processing {file_path}: {e}")
            return []

    def _remove_file_vectors(self, file_path: Path):
        """Remove existing vectors for a file."""
        try:
            results, _ = self.client.scroll(
                collection_name=self.config.collection_name,
                scroll_filter=Filter(
                    must=[
                        FieldCondition(key="file_path", match={"value": str(file_path)})
                    ]
                ),
                limit=1000,
            )

            if results:
                ids = [point.id for point in results]
                self.client.delete(
                    collection_name=self.config.collection_name, points_selector=ids
                )
        except Exception as e:
            print(f"⚠️  Could not remove existing vectors: {e}")

    def get_changed_files(self) -> List[Path]:
        """Get files that need updating."""
        cache = self._load_cache()
        changed = []

        for file_path in self._get_files():
            file_key = str(file_path)
            current_hash = self._file_hash(file_path)

            if file_key not in cache or cache[file_key].get("hash") != current_hash:
                changed.append(file_path)

        return changed

    def vectorize_files(self, file_paths: Optional[List[Path]] = None) -> int:
        """Vectorize files."""
        if file_paths is None:
            file_paths = self.get_changed_files()

        if not file_paths:
            print("No files to process")
            return 0

        cache = self._load_cache()
        total_vectors = 0

        print(f"Processing {len(file_paths)} files...")

        for file_path in file_paths:
            print(f"  {file_path.name}")

            # Remove existing vectors
            self._remove_file_vectors(file_path)

            # Process file
            documents = self._process_file(file_path)
            if not documents:
                continue

            # Generate embeddings
            contents = [doc["content"] for doc in documents]
            embeddings = self.model.encode(contents, batch_size=self.config.batch_size)

            # Create points
            points = []
            for doc, embedding in zip(documents, embeddings):
                point = PointStruct(
                    id=hash(f"{doc['file_path']}_{doc['chunk_index']}") & 0x7FFFFFFF,
                    vector=embedding.tolist(),
                    payload=doc,
                )
                points.append(point)

            # Upload to Qdrant
            if points:
                self.client.upsert(
                    collection_name=self.config.collection_name, points=points
                )
                total_vectors += len(points)

                # Update cache
                cache[str(file_path)] = {
                    "hash": documents[0]["file_hash"],
                    "processed": datetime.now().isoformat(),
                    "chunks": len(documents),
                }

        # Save cache
        self._save_cache(cache)

        print(f"✅ Processed {total_vectors} chunks from {len(file_paths)} files")
        return total_vectors

    def search(
        self,
        query: str,
        limit: int = None,
        min_score: float = None,
    ) -> List[Dict]:
        """Search documents."""
        # Use config defaults if not specified
        if limit is None:
            limit = self.config.default_max_results
        if min_score is None:
            min_score = self.config.default_min_score

        # Generate query embedding
        query_vector = self.model.encode([query])[0].tolist()

        # No filtering needed - search all documents

        # Search
        try:
            results = self.client.search(
                collection_name=self.config.collection_name,
                query_vector=query_vector,
                limit=limit,
                with_payload=True,
                score_threshold=min_score,
            )

            return [
                {
                    "content": hit.payload.get("content", ""),
                    "file_path": hit.payload.get("file_path", ""),
                    "title": hit.payload.get("title", ""),
                    "category": hit.payload.get("category", ""),
                    "score": hit.score,
                    "id": hit.id,
                }
                for hit in results
            ]

        except Exception as e:
            print(f"❌ Search error: {e}")
            return []


def main():
    """CLI interface."""
    # Load config first to get environment defaults
    config = SimpleConfig()

    parser = argparse.ArgumentParser(description="Obsidian Vector Search")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Init command
    subparsers.add_parser("init", help="Initialize with all files")

    # Update command
    subparsers.add_parser("update", help="Update changed files")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search documents")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument(
        "--limit",
        type=int,
        default=config.default_max_results,
        help=f"Max results (default: {config.default_max_results})",
    )
    search_parser.add_argument(
        "--min-score",
        type=float,
        default=config.default_min_score,
        help=f"Min similarity score (default: {config.default_min_score})",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        system = VectorSystem()

        if args.command == "init":
            all_files = system._get_files()
            system.vectorize_files(all_files)

        elif args.command == "update":
            system.vectorize_files()

        elif args.command == "search":
            results = system.search(
                query=args.query,
                limit=args.limit,
                min_score=args.min_score,
            )

            if not results:
                print("No results found")
                return

            print(f"\nFound {len(results)} results for '{args.query}':")
            print("=" * 60)

            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['title']} (Score: {result['score']:.3f})")
                print(f"   File: {Path(result['file_path']).name}")

                # Show content preview (first 100 characters)
                preview = result["content"][:100].replace("\n", " ").strip()
                if len(result["content"]) > 100:
                    preview += "..."
                print(f"   Preview: {preview}")
                print(f"   Path: {result['file_path']}")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
