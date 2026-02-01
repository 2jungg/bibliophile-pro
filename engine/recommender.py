import lancedb
import pandas as pd
import numpy as np
import networkx as nx
from .preprocess import clean_korean_text
from .embeddings import EmbeddingEngine
import os

class QuantumRecommender:
    def __init__(self, db_path="./data/lancedb", table_name="books"):
        self.db_path = db_path
        self.table_name = table_name
        self.db = lancedb.connect(db_path)
        self.embedding_engine = None
        self.graph = nx.Graph()
        self.table = None

    def initialize_db(self, df, embedding_engine):
        self.embedding_engine = embedding_engine
        
        # Preprocess and embed
        df['clean_description'] = df['description'].apply(clean_korean_text)
        embeddings = self.embedding_engine.fit_transform(df['clean_description'].tolist())
        df['vector'] = list(embeddings)
        
        # Create LanceDB table
        if self.table_name in self.db.table_names():
            self.db.drop_table(self.table_name)
        
        self.table = self.db.create_table(self.table_name, data=df)
        self._build_knowledge_graph(df)

    def _build_knowledge_graph(self, df):
        """
        Builds a NetworkX graph where nodes are books and edges represent 
        shared metadata (Author, Category, Publisher).
        """
        self.graph.clear()
        for idx, row in df.iterrows():
            book_id = row['title'] # Using title as identifier for simplicity in graph
            self.graph.add_node(book_id, type='book', author=row['author'], category=row['category'])
            
            # Connect books by author
            author_node = f"author:{row['author']}"
            self.graph.add_edge(book_id, author_node, relation='authored_by')
            
            # Connect books by category
            cat_node = f"category:{row['category']}"
            self.graph.add_edge(book_id, cat_node, relation='in_category')

    def recommend(self, book_title, top_n=5):
        if self.table is None:
            self.table = self.db.open_table(self.table_name)
        
        # 1. Get query book
        query_res = self.table.search().where(f"title = '{book_title}'").limit(1).to_pandas()
        if query_res.empty:
            return f"Book '{book_title}' not found in database."
        
        query_vector = query_res.iloc[0]['vector']
        
        # 2. Semantic Search (LanceDB)
        semantic_results = self.table.search(query_vector).limit(top_n * 3).to_pandas()
        
        # 3. Graph-based Re-ranking (Quantum Engine logic)
        # We calculate "Graph Distance" from the query book to semantic candidates
        scores = []
        for idx, candidate in semantic_results.iterrows():
            cand_title = candidate['title']
            if cand_title == book_title:
                continue
            
            # Calculate shortest path in graph (smaller is better)
            try:
                path_len = nx.shortest_path_length(self.graph, book_title, cand_title)
                # Normalize graph score: 1.0 for path_len 2 (shared author/cat), 0.5 for 4, etc.
                graph_score = 1.0 / (path_len / 2.0)
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                graph_score = 0.1
            
            # Combine scores: Vector similarity + Weighted Graph Score
            # LanceDB distance is usually L2 or Cosine. If cosine similarity, higher is better.
            # Assuming distance is L2 (lower is better), we convert to similarity.
            # For simplicity, we'll use a placeholder logic here.
            semantic_score = 1.0 / (1.0 + candidate['_distance'])
            
            final_score = (0.6 * semantic_score) + (0.4 * graph_score)
            
            reasoning = self._generate_reasoning(candidate, graph_score)
            
            scores.append({
                "title": candidate['title'],
                "author": candidate['author'],
                "category": candidate['category'],
                "final_score": final_score,
                "reasoning": reasoning
            })
            
        # Sort by final score
        scores.sort(key=lambda x: x['final_score'], reverse=True)
        return scores[:top_n]

    def _generate_reasoning(self, cand, graph_score):
        reasons = []
        if graph_score >= 1.0:
            reasons.append("same author or category")
        if graph_score > 0.4:
            reasons.append("closely linked in the metadata graph")
        
        semantic_desc = "deep semantic similarity in content and themes"
        
        if not reasons:
            return f"Recommended due to {semantic_desc}."
        else:
            return f"Recommended due to {', '.join(reasons)} and {semantic_desc}."
