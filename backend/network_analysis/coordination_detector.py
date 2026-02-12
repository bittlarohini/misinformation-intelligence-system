"""
Coordination Detector - NO community dependency!
Pure NetworkX with simple clustering
"""

import networkx as nx
import numpy as np
from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Any
from datetime import datetime, timedelta
import hashlib

class CoordinationDetector:
    def __init__(self):
        """Initialize network coordination detector"""
        print("🚀 Loading Coordination Detector...")
        self.graph = nx.Graph()
        print("✅ Coordination Detector initialized successfully")
    
    def build_network(self, posts: List[Dict]) -> nx.Graph:
        """
        Build network from social media posts
        
        Args:
            posts: List of posts with user_id, content, timestamp, platform
        """
        G = nx.Graph()
        
        # Add nodes (users)
        user_posts = defaultdict(list)
        for post in posts:
            user_id = post.get('user_id')
            if user_id:
                if not G.has_node(user_id):
                    G.add_node(user_id, 
                              type='user',
                              platform=post.get('platform', 'unknown'),
                              posts_count=1)
                user_posts[user_id].append(post)
        
        # 1. Same content sharing
        content_groups = defaultdict(list)
        for post in posts:
            content_hash = self.hash_content(post.get('content', ''))
            user_id = post.get('user_id')
            if user_id and content_hash:
                content_groups[content_hash].append(user_id)
        
        for content_hash, users in content_groups.items():
            if len(users) > 1:
                # Remove duplicates
                users = list(set(users))
                for i in range(len(users)):
                    for j in range(i+1, len(users)):
                        if G.has_edge(users[i], users[j]):
                            G[users[i]][users[j]]['weight'] += 1
                            G[users[i]][users[j]]['reasons'].add('same_content')
                        else:
                            G.add_edge(users[i], users[j], 
                                     weight=1, 
                                     reasons={'same_content'},
                                     content_hash=content_hash)
        
        # 2. Temporal proximity (posting at same time)
        posts_by_time = []
        for post in posts:
            ts = post.get('timestamp')
            if ts:
                try:
                    dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                    posts_by_time.append((dt, post))
                except:
                    continue
        
        posts_by_time.sort(key=lambda x: x[0])
        time_window = timedelta(minutes=5)
        
        for i in range(len(posts_by_time)):
            for j in range(i+1, min(i+20, len(posts_by_time))):
                time1, post1 = posts_by_time[i]
                time2, post2 = posts_by_time[j]
                
                if abs(time1 - time2) <= time_window:
                    user1 = post1.get('user_id')
                    user2 = post2.get('user_id')
                    
                    if user1 and user2 and user1 != user2:
                        if G.has_edge(user1, user2):
                            G[user1][user2]['weight'] += 0.5
                            G[user1][user2]['reasons'].add('temporal')
                        else:
                            G.add_edge(user1, user2, 
                                     weight=0.5,
                                     reasons={'temporal'})
        
        # 3. Cross-platform activity
        platform_groups = defaultdict(list)
        for post in posts:
            user_id = post.get('user_id')
            platform = post.get('platform', 'unknown')
            if user_id:
                platform_groups[(user_id, platform)].append(post)
        
        # Connect users active on multiple platforms
        user_platforms = defaultdict(set)
        for (user_id, platform), _ in platform_groups.items():
            user_platforms[user_id].add(platform)
        
        for user_id, platforms in user_platforms.items():
            if len(platforms) > 1:
                # This user is active on multiple platforms - potential connector
                pass
        
        self.graph = G
        return G
    
    def hash_content(self, content: str) -> str:
        """Simple content hashing for grouping"""
        if not content:
            return ""
        if isinstance(content, dict):
            content = str(content)
        return hashlib.md5(str(content).encode()).hexdigest()[:8]
    
    def detect_communities(self, G: nx.Graph) -> Dict:
        """Simple community detection without python-louvain"""
        communities = {}
        
        if len(G.nodes) == 0:
            return communities
        
        # Simple connected components as base communities
        components = list(nx.connected_components(G))
        
        for i, component in enumerate(components):
            if len(component) >= 3:  # Only consider groups of 3+
                # Further split large components using degree centrality
                if len(component) > 10:
                    subgraph = G.subgraph(component)
                    # Use greedy modularity if available, otherwise keep as one
                    try:
                        from networkx.algorithms.community import greedy_modularity_communities
                        sub_communities = greedy_modularity_communities(subgraph)
                        for j, sub_comm in enumerate(sub_communities):
                            for node in sub_comm:
                                communities[node] = f"{i}_{j}"
                    except:
                        for node in component:
                            communities[node] = str(i)
                else:
                    for node in component:
                        communities[node] = str(i)
        
        return communities
    
    def find_coordinated_networks(self, posts: List[Dict], 
                                 timeframe_hours: int = 24) -> Dict:
        """
        Find coordinated disinformation networks
        
        Returns:
        {
            'clusters': list of suspicious user clusters,
            'graph_data': networkx graph data for visualization,
            'metrics': network analysis metrics,
            'suspicious_activities': list
        }
        """
        # Build network
        G = self.build_network(posts)
        
        if len(G.nodes) == 0:
            return {
                'clusters': [],
                'graph_data': self.graph_to_json(G),
                'metrics': {
                    'total_users': 0,
                    'total_interactions': 0,
                    'graph_density': 0,
                    'num_communities': 0
                },
                'suspicious_activities': [],
                'timestamp': datetime.now().isoformat()
            }
        
        # Detect communities using our simple method
        communities = self.detect_communities(G)
        
        # Group users by community
        community_groups = defaultdict(list)
        for user, comm_id in communities.items():
            community_groups[comm_id].append(user)
        
        # Analyze each community
        clusters = []
        for comm_id, users in community_groups.items():
            if len(users) < 2:
                continue
                
            # Calculate subgraph for this community
            subgraph = G.subgraph(users)
            
            # Metrics
            density = nx.density(subgraph)
            degrees = [d for _, d in subgraph.degree()]
            avg_degree = np.mean(degrees) if degrees else 0
            
            # Count triangles (cliques)
            try:
                triangle_count = sum(nx.triangles(subgraph).values()) // 3
            except:
                triangle_count = 0
            
            # Suspicion score
            suspicion_score = self.calculate_suspicion_score(subgraph, users)
            
            # Only include suspicious clusters
            if suspicion_score > 0.4:
                clusters.append({
                    'cluster_id': comm_id,
                    'size': len(users),
                    'users': users[:10],  # First 10 users
                    'density': round(density, 3),
                    'avg_degree': round(avg_degree, 2),
                    'triangle_count': triangle_count,
                    'suspicion_score': round(suspicion_score, 3),
                    'coordinated_activities': self.find_coordinated_activities(subgraph)
                })
        
        # Sort by suspicion score
        clusters.sort(key=lambda x: x['suspicion_score'], reverse=True)
        
        # Find suspicious activities
        suspicious_activities = self.detect_suspicious_activities(posts, G)
        
        return {
            'clusters': clusters[:5],  # Top 5 most suspicious clusters
            'graph_data': self.graph_to_json(G),
            'metrics': {
                'total_users': len(G.nodes),
                'total_interactions': len(G.edges),
                'graph_density': round(nx.density(G), 3),
                'num_communities': len(set(communities.values())) if communities else 0
            },
            'suspicious_activities': suspicious_activities[:5],
            'timestamp': datetime.now().isoformat()
        }
    
    def calculate_suspicion_score(self, subgraph: nx.Graph, users: List) -> float:
        """Calculate how suspicious this community is"""
        if len(users) < 2:
            return 0.0
        
        # Factors:
        # 1. High density (too connected)
        density = nx.density(subgraph)
        
        # 2. High average edge weight
        weights = [d['weight'] for _, _, d in subgraph.edges(data=True)]
        avg_weight = np.mean(weights) if weights else 0
        
        # 3. Number of triangles (cliques)
        try:
            triangles = sum(nx.triangles(subgraph).values()) // 3
            triangle_score = min(triangles / max(len(users), 1), 1.0)
        except:
            triangle_score = 0.0
        
        # 4. Edge reasons - multiple coordination methods
        reason_counts = defaultdict(int)
        for _, _, d in subgraph.edges(data=True):
            reasons = d.get('reasons', set())
            for reason in reasons:
                reason_counts[reason] += 1
        
        coordination_depth = len(reason_counts) / 3.0  # Normalize by number of reason types
        coordination_depth = min(coordination_depth, 1.0)
        
        # Weighted combination
        score = (density * 0.3 + 
                avg_weight * 0.25 + 
                triangle_score * 0.2 + 
                coordination_depth * 0.25)
        
        return min(score, 1.0)
    
    def find_coordinated_activities(self, subgraph: nx.Graph) -> List[Dict]:
        """Find specific coordinated activities in the network"""
        activities = []
        
        # Find high-weight edges (frequent interactions)
        for u, v, data in subgraph.edges(data=True):
            if data.get('weight', 0) > 3:
                reasons = list(data.get('reasons', {'unknown'}))
                activities.append({
                    'type': 'frequent_interaction',
                    'users': [str(u), str(v)],
                    'weight': data['weight'],
                    'reasons': reasons[:2],
                    'severity': 'high' if data['weight'] > 5 else 'medium'
                })
        
        # Find triangles (3-node cliques)
        try:
            triangles = []
            for node in subgraph.nodes():
                neighbors = list(subgraph.neighbors(node))
                for i in range(len(neighbors)):
                    for j in range(i+1, len(neighbors)):
                        if subgraph.has_edge(neighbors[i], neighbors[j]):
                            triangle = [str(node), str(neighbors[i]), str(neighbors[j])]
                            triangles.append(sorted(triangle))
            
            # Remove duplicates
            unique_triangles = []
            for t in triangles:
                if t not in unique_triangles:
                    unique_triangles.append(t)
            
            for triangle in unique_triangles[:3]:
                activities.append({
                    'type': 'triangle',
                    'users': triangle,
                    'size': 3,
                    'severity': 'high'
                })
        except:
            pass
        
        return activities[:5]  # Top 5 activities
    
    def detect_suspicious_activities(self, posts: List[Dict], G: nx.Graph) -> List[Dict]:
        """Detect individual suspicious activities"""
        suspicious = []
        
        # Group by platform
        platform_counts = defaultdict(int)
        for post in posts:
            platform = post.get('platform', 'unknown')
            platform_counts[platform] += 1
        
        # Find burst activity
        timestamps = []
        for post in posts:
            ts = post.get('timestamp')
            if ts:
                try:
                    timestamps.append(datetime.fromisoformat(ts.replace('Z', '+00:00')))
                except:
                    pass
        
        if len(timestamps) > 5:
            timestamps.sort()
            time_diffs = [(timestamps[i+1] - timestamps[i]).total_seconds() 
                        for i in range(len(timestamps)-1)]
            avg_diff = np.mean(time_diffs) if time_diffs else float('inf')
            
            if avg_diff < 30:  # Less than 30 seconds average
                suspicious.append({
                    'type': 'burst_activity',
                    'description': 'Unusually rapid posting detected',
                    'avg_time_between_posts': f'{avg_diff:.1f} seconds',
                    'severity': 'high'
                })
            elif avg_diff < 120:
                suspicious.append({
                    'type': 'burst_activity',
                    'description': 'Rapid posting pattern detected',
                    'avg_time_between_posts': f'{avg_diff:.1f} seconds',
                    'severity': 'medium'
                })
        
        # Check for cross-platform activity
        user_platforms = defaultdict(set)
        for post in posts:
            user_id = post.get('user_id')
            platform = post.get('platform', 'unknown')
            if user_id:
                user_platforms[user_id].add(platform)
        
        multi_platform_users = [u for u, p in user_platforms.items() if len(p) >= 3]
        if multi_platform_users:
            suspicious.append({
                'type': 'cross_platform',
                'description': f'{len(multi_platform_users)} users active on 3+ platforms',
                'users': multi_platform_users[:5],
                'severity': 'medium'
            })
        
        return suspicious[:5]
    
    def graph_to_json(self, G: nx.Graph) -> Dict:
        """Convert NetworkX graph to JSON for frontend visualization"""
        nodes = []
        seen_nodes = set()
        
        for node in G.nodes():
            if node not in seen_nodes and len(nodes) < 50:
                seen_nodes.add(node)
                nodes.append({
                    'id': str(node),
                    'label': str(node)[:6],
                    'degree': G.degree(node),
                    'type': 'user'
                })
        
        edges = []
        seen_edges = set()
        
        for u, v, data in G.edges(data=True):
            edge_key = f"{min(u,v)}_{max(u,v)}"
            if edge_key not in seen_edges and len(edges) < 100:
                seen_edges.add(edge_key)
                reasons = list(data.get('reasons', {'unknown'}))
                edges.append({
                    'source': str(u),
                    'target': str(v),
                    'weight': data.get('weight', 1),
                    'reason': reasons[0] if reasons else 'unknown',
                    'reasons': reasons[:2]
                })
        
        return {
            'nodes': nodes,
            'edges': edges
        }

# Singleton instance
coordination_detector = CoordinationDetector()