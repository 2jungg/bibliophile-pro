#!/usr/bin/env python3
import sys
import os
import pandas as pd
from engine.recommender import QuantumRecommender
from engine.embeddings import EmbeddingEngine
from data.seed_data import get_seed_books

def main():
    db_path = "/home/ubuntu/projects/bibliophile_pro/data/lancedb"
    table_name = "books"
    
    # Initialize Recommender
    recommender = QuantumRecommender(db_path=db_path, table_name=table_name)
    
    # Check if DB exists or needs initialization
    if not os.path.exists(db_path) or table_name not in recommender.db.table_names():
        print("Initializing database with seed data...")
        seed_books = get_seed_books()
        df = pd.DataFrame(seed_books)
        
        # Initialize embedding engine
        engine = EmbeddingEngine(use_lsa=True, n_components=50)
        recommender.initialize_db(df, engine)
        print(f"Database initialized with {len(df)} books.")
    else:
        # Load existing table and engine
        # In a production app, we'd load the fitted engine. 
        # For this CLI, we'll re-fit on existing data if needed or mock it.
        df = recommender.db.open_table(table_name).to_pandas()
        engine = EmbeddingEngine(use_lsa=True, n_components=50)
        engine.fit_transform(df['description'].tolist())
        recommender.embedding_engine = engine
        recommender._build_knowledge_graph(df)

    if len(sys.argv) < 2:
        print("\nUsage: python3 recommend.py \"Book Title\"")
        print("\nExample Books in System:")
        titles = [b['title'] for b in get_seed_books()[:10]]
        for t in titles:
            print(f"- {t}")
        sys.exit(0)

    query_title = sys.argv[1]
    print(f"\nSearching for recommendations for: '{query_title}'...")
    
    results = recommender.recommend(query_title)
    
    if isinstance(results, str):
        print(results)
        return

    print(f"\n{'='*60}")
    print(f"TOP 5 RECOMMENDATIONS FOR: {query_title}")
    print(f"{'='*60}")
    
    for i, res in enumerate(results, 1):
        print(f"{i}. {res['title']} by {res['author']} [{res['category']}]")
        print(f"   Reason: {res['reasoning']}")
        print(f"   Match Score: {res['final_score']:.4f}")
        print("-" * 60)

if __name__ == "__main__":
    main()
