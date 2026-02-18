import os
import openai
import json
import pickle
from typing import List, Dict, Any, Optional, Tuple
from database import Neo4jDatabase
import logging
import numpy as np
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class GraphNode:
    id: str
    label: str
    properties: Dict[str, Any]
    embedding: Optional[List[float]] = None

@dataclass
class GraphPath:
    nodes: List[GraphNode]
    relationships: List[str]
    relevance_score: float

class TrueGraphRAG:
    def __init__(self, db: Neo4jDatabase):
        self.db = db
        self.client = None
        self._init_openai()
        self.node_embeddings = {}  # Will be loaded from disk if available
        
        # Try to load existing embeddings
        self.load_embeddings()
        
    def _init_openai(self):
        """Initialize OpenAI client"""
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.client = openai.OpenAI(api_key=api_key)
            logger.info("OpenAI client initialized")
        else:
            logger.error("OpenAI API key required for Graph RAG")
            raise ValueError("OPENAI_API_KEY not found")
    
    def create_embeddings(self, force_recreate: bool = False):
        """Create embeddings for all nodes in the graph"""
        if not force_recreate and self.node_embeddings:
            logger.info(f"Embeddings already exist ({len(self.node_embeddings)} nodes). Use force_recreate=True to regenerate.")
            return
        
        logger.info("Creating embeddings for graph nodes...")
        
        # Get all nodes from Neo4j
        nodes = self._get_all_nodes()
        
        for node in nodes:
            # Generate text representation of node
            node_text = self._node_to_text(node)
            
            # Create embedding
            embedding = self._create_embedding(node_text)
            
            # Store embedding
            self.node_embeddings[node['id']] = {
                'embedding': embedding,
                'text': node_text,
                'node': node
            }
        
        logger.info(f"Created embeddings for {len(nodes)} nodes")
        
        # Save embeddings to disk
        self.save_embeddings()
    
    def clear_embeddings(self):
        """Clear all embeddings from memory and disk"""
        try:
            self.node_embeddings = {}
            file_path = self._get_embeddings_file_path()
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info("Embeddings file removed")
            logger.info("Embeddings cleared successfully")
        except Exception as e:
            logger.error(f"Error clearing embeddings: {e}")
    
    def embeddings_exist(self) -> bool:
        """Check if embeddings already exist"""
        return len(self.node_embeddings) > 0
    
    def get_embeddings_stats(self) -> Dict[str, Any]:
        """Get statistics about embeddings"""
        return {
            "total_embeddings": len(self.node_embeddings),
            "storage_file": self._get_embeddings_file_path(),
            "file_exists": os.path.exists(self._get_embeddings_file_path()),
            "last_updated": self._get_file_modification_time()
        }
    
    def _get_file_modification_time(self) -> Optional[str]:
        """Get the last modification time of embeddings file"""
        try:
            file_path = self._get_embeddings_file_path()
            if os.path.exists(file_path):
                mtime = os.path.getmtime(file_path)
                import datetime
                return datetime.datetime.fromtimestamp(mtime).isoformat()
            return None
        except Exception:
            return None
    
    def _get_embeddings_file_path(self) -> str:
        """Get the file path for storing embeddings"""
        return "embeddings.pkl"
    
    def save_embeddings(self):
        """Save embeddings to disk"""
        try:
            file_path = self._get_embeddings_file_path()
            with open(file_path, 'wb') as f:
                pickle.dump(self.node_embeddings, f)
            logger.info(f"Embeddings saved to {file_path}")
        except Exception as e:
            logger.error(f"Error saving embeddings: {e}")
    
    def load_embeddings(self) -> bool:
        """Load embeddings from disk"""
        try:
            file_path = self._get_embeddings_file_path()
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    self.node_embeddings = pickle.load(f)
                logger.info(f"Embeddings loaded from {file_path} ({len(self.node_embeddings)} nodes)")
                
                # Validate that embeddings match current database
                if self._validate_embeddings():
                    logger.info("Embeddings validated successfully")
                    return True
                else:
                    logger.warning("Embeddings are outdated, will recreate")
                    self.node_embeddings = {}
                    return False
            else:
                logger.info("No embeddings file found")
                return False
        except Exception as e:
            logger.error(f"Error loading embeddings: {e}")
            return False
    
    def _validate_embeddings(self) -> bool:
        """Check if stored embeddings match current database"""
        try:
            current_nodes = self._get_all_nodes()
            current_node_ids = {node['id'] for node in current_nodes}
            stored_node_ids = set(self.node_embeddings.keys())
            
            # Check if all current nodes have embeddings
            missing_embeddings = current_node_ids - stored_node_ids
            if missing_embeddings:
                logger.warning(f"Missing embeddings for {len(missing_embeddings)} nodes")
                return False
            
            # Check if we have extra embeddings for deleted nodes
            extra_embeddings = stored_node_ids - current_node_ids
            if extra_embeddings:
                logger.info(f"Removing embeddings for {len(extra_embeddings)} deleted nodes")
                for node_id in extra_embeddings:
                    del self.node_embeddings[node_id]
            
            return True
        except Exception as e:
            logger.error(f"Error validating embeddings: {e}")
            return False
    
    def _get_all_nodes(self) -> List[Dict[str, Any]]:
        """Get all nodes from Neo4j"""
        with self.db.driver.session() as session:
            result = session.run("""
                MATCH (n)
                RETURN n.id as id, labels(n)[0] as label, properties(n) as properties
            """)
            return [dict(record) for record in result]
    
    def _node_to_text(self, node: Dict[str, Any]) -> str:
        """Convert node to text representation for embedding"""
        label = node['label']
        props = node['properties']
        
        if label == 'Company':
            return f"Company: {props.get('name', '')} in {props.get('industry', '')} industry, {props.get('size', '')} size, located in {props.get('location', '')}. {props.get('description', '')}"
        
        elif label == 'Job':
            return f"Job: {props.get('title', '')} at company, requires {', '.join(props.get('requirements', []))}, located in {props.get('location', '')}, {props.get('job_type', '')} position, {props.get('experience_level', '')} level. {props.get('description', '')}"
        
        elif label == 'Candidate':
            return f"Candidate: {props.get('name', '')} with {props.get('experience_years', 0)} years experience, skills: {', '.join(props.get('skills', []))}, located in {props.get('location', '')}, education: {props.get('education', '')}"
        
        elif label == 'Skill':
            return f"Skill: {props.get('name', '')} in {props.get('category', '')} category, {props.get('level', '')} level"
        
        elif label == 'User':
            return f"User: {props.get('name', '')} working as {props.get('role', '')} with {props.get('experience_years', 0)} years experience"
        
        else:
            return f"{label}: {str(props)}"
    
    def _create_embedding(self, text: str) -> List[float]:
        """Create embedding using OpenAI"""
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error creating embedding: {e}")
            return [0.0] * 1536  # Fallback embedding
    
    def query(self, question: str) -> Dict[str, Any]:
        """Main Graph RAG query method"""
        try:
            logger.info(f"Processing query: {question}")
            
            # 1. Generate question embedding
            question_embedding = self._create_embedding(question)
            logger.info("Question embedding created successfully")
            
            # 2. Find semantically similar nodes
            similar_nodes = self._find_similar_nodes(question_embedding, top_k=5)
            logger.info(f"Found {len(similar_nodes)} similar nodes")
            
            # 3. Retrieve relevant subgraph
            subgraph = self._retrieve_subgraph(similar_nodes)
            logger.info(f"Retrieved subgraph with {len(subgraph.nodes)} nodes")
            
            # 4. Generate answer using RAG
            answer = self._generate_answer(question, subgraph)
            logger.info("Answer generated successfully")
            
            return {
                "answer": answer,
                "sources": [
                    {
                        "id": node.id,
                        "label": node.label,
                        "type": "graph_node",
                        "relevance": "high" if node.id in [nid for nid, _ in similar_nodes] else "medium"
                    }
                    for node in subgraph.nodes
                ],
                "confidence": self._calculate_confidence(similar_nodes),
                "subgraph_size": len(subgraph.nodes)
            }
            
        except Exception as e:
            logger.error(f"Error in Graph RAG query: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "confidence": 0.0,
                "subgraph_size": 0
            }
    
    def _find_similar_nodes(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[str, float]]:
        """Find top-k most similar nodes using cosine similarity"""
        similarities = []
        
        for node_id, node_data in self.node_embeddings.items():
            node_embedding = node_data['embedding']
            similarity = self._cosine_similarity(query_embedding, node_embedding)
            similarities.append((node_id, similarity))
        
        # Sort by similarity and return top-k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
        except:
            return 0.0
    
    def _retrieve_subgraph(self, similar_nodes: List[Tuple[str, float]]) -> GraphPath:
        """Retrieve relevant subgraph from similar nodes"""
        all_nodes = []
        all_relationships = []
        
        # Get nodes and their immediate neighbors
        for node_id, similarity in similar_nodes:
            subgraph = self._get_node_neighborhood(node_id, depth=2)
            all_nodes.extend(subgraph['nodes'])
            all_relationships.extend(subgraph['relationships'])
        
        logger.info(f"Total nodes retrieved: {len(all_nodes)}")
        if all_nodes:
            logger.info(f"Sample node structure: {all_nodes[0]}")
        
        # Create simple GraphNode objects with basic structure
        unique_nodes = {}
        for node in all_nodes:
            try:
                # Handle different node formats from Neo4j
                if isinstance(node, dict):
                    if 'id' in node:
                        node_id = node['id']
                    elif 'properties' in node and 'id' in node['properties']:
                        node_id = node['properties']['id']
                    else:
                        logger.warning(f"Node missing id: {node}")
                        continue
                        
                    # Get label
                    if 'labels' in node:
                        label = list(node['labels'])[0] if node['labels'] else 'Unknown'
                    elif 'label' in node:
                        label = node['label']
                    else:
                        label = 'Unknown'
                    
                    # Get properties
                    if 'properties' in node:
                        properties = node['properties']
                    else:
                        properties = {k: v for k, v in node.items() if k not in ['id', 'labels', 'label']}
                    
                    if node_id not in unique_nodes:
                        unique_nodes[node_id] = GraphNode(
                            id=str(node_id),
                            label=str(label),
                            properties=properties
                        )
                        logger.info(f"Created GraphNode: id={node_id}, label={label}")
            except Exception as e:
                logger.error(f"Error processing node {node}: {e}")
                continue
        
        logger.info(f"Created {len(unique_nodes)} unique GraphNode objects")
        
        # Debug: Check the first GraphNode object
        if unique_nodes:
            first_node = list(unique_nodes.values())[0]
            logger.info(f"First GraphNode: id={first_node.id}, label={first_node.label}, properties_keys={list(first_node.properties.keys())}")
        
        return GraphPath(
            nodes=list(unique_nodes.values()),
            relationships=list(set(all_relationships)),
            relevance_score=sum(score for _, score in similar_nodes) / len(similar_nodes)
        )
    
    def _get_node_neighborhood(self, node_id: str, depth: int = 2) -> Dict[str, Any]:
        """Get neighborhood of a node up to specified depth"""
        with self.db.driver.session() as session:
            query = f"""
            MATCH (start {{id: $node_id}})
            CALL apoc.path.subgraphNodes(start, {{maxLevel: {depth}}})
            YIELD node
            WITH collect(node) as nodes
            MATCH (n)-[r]-(m)
            WHERE n IN nodes AND m IN nodes
            RETURN nodes, collect(distinct type(r)) as relationships
            """
            
            try:
                result = session.run(query, {"node_id": node_id})
                record = result.single()
                if record:
                    # Convert APOC nodes to same format as simple query
                    nodes = []
                    for node in record["nodes"]:
                        node_dict = dict(node)
                        node_dict['labels'] = list(node.labels) if hasattr(node, 'labels') else []
                        nodes.append(node_dict)
                    
                    return {
                        "nodes": nodes,
                        "relationships": record["relationships"]
                    }
            except Exception as e:
                logger.warning(f"APOC not available, using simple query: {e}")
                # Fallback to simple query
                return self._get_node_neighborhood_simple(node_id)
            
            return {"nodes": [], "relationships": []}
    
    def _get_node_neighborhood_simple(self, node_id: str) -> Dict[str, Any]:
        """Simple fallback for getting node neighborhood"""
        with self.db.driver.session() as session:
            # Get immediate neighbors with labels
            result = session.run("""
                MATCH (n {id: $node_id})-[r]-(m)
                RETURN n, m, type(r) as rel_type, labels(n) as n_labels, labels(m) as m_labels
            """, {"node_id": node_id})
            
            nodes = []
            relationships = []
            
            for record in result:
                # Convert Neo4j nodes to proper structure with labels
                n_node = {
                    'id': record["n"].get('id'),
                    'labels': record["n_labels"],
                    'properties': dict(record["n"])
                }
                m_node = {
                    'id': record["m"].get('id'),
                    'labels': record["m_labels"],
                    'properties': dict(record["m"])
                }
                
                nodes.extend([n_node, m_node])
                relationships.append(record["rel_type"])
            
            return {
                "nodes": nodes,
                "relationships": relationships
            }
    
    def _generate_answer(self, question: str, subgraph: GraphPath) -> str:
        """Generate answer using LLM with graph context"""
        # Prepare context from subgraph
        context = self._subgraph_to_context(subgraph)
        
        # Create prompt for LLM
        prompt = f"""
        You are an AI assistant for an Applicant Tracking System (ATS). 
        
        Question: {question}
        
        Based on the following information from our knowledge graph:
        {context}
        
        Provide a helpful, accurate response that answers the question using the graph data.
        If you have specific information, include it. If not, provide general guidance.
        Keep the response concise but informative.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful ATS assistant that provides accurate information based on the knowledge graph data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return f"Based on the graph data: {context[:200]}..."
    
    def _subgraph_to_context(self, subgraph: GraphPath) -> str:
        """Convert subgraph to text context for LLM"""
        if not subgraph.nodes:
            return "No relevant data found in the knowledge graph."
        
        context_parts = []
        for i, node in enumerate(subgraph.nodes):
            try:
                logger.info(f"Processing node {i}: {type(node)}")
                logger.info(f"Node attributes: {dir(node)}")
                
                # Safely access node properties
                label = getattr(node, 'label', 'Unknown')
                properties = getattr(node, 'properties', {})
                
                logger.info(f"Node {i}: label={label}, properties={properties}")
                
                if label == 'Company':
                    context_parts.append(f"Company: {properties.get('name', 'Unknown')}")
                elif label == 'Job':
                    context_parts.append(f"Job: {properties.get('title', 'Unknown')}")
                elif label == 'Candidate':
                    context_parts.append(f"Candidate: {properties.get('name', 'Unknown')}")
                elif label == 'Skill':
                    context_parts.append(f"Skill: {properties.get('name', 'Unknown')}")
                elif label == 'User':
                    context_parts.append(f"User: {properties.get('name', 'Unknown')}")
                else:
                    context_parts.append(f"{label}: {str(properties)[:100]}")
            except Exception as e:
                logger.error(f"Error processing node {i} in context: {e}")
                logger.error(f"Node type: {type(node)}")
                logger.error(f"Node content: {node}")
                context_parts.append("Unknown node")
        
        logger.info(f"Context parts: {context_parts}")
        return "\n".join(context_parts) if context_parts else "No relevant data found in the knowledge graph."
    
    def _calculate_confidence(self, similar_nodes: List[Tuple[str, float]]) -> float:
        """Calculate confidence based on similarity scores"""
        if not similar_nodes:
            return 0.0
        
        # Average similarity score, normalized to 0-1
        avg_similarity = sum(score for _, score in similar_nodes) / len(similar_nodes)
        return min(1.0, max(0.0, avg_similarity))
