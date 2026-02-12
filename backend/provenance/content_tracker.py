import hashlib
import numpy as np
from PIL import Image
import cv2
from datetime import datetime
from typing import Dict, List, Optional
import json
from collections import defaultdict

class ContentTracker:
    def __init__(self):
        """Initialize content provenance tracker"""
        self.content_registry = defaultdict(list)
        self.hash_db = {}
        
    def track_content(self, content: Dict) -> Dict:
        """
        Track content across platforms and detect modifications
        
        Returns:
        {
            'content_id': str,
            'original_source': dict,
            'modifications': list,
            'spread_network': list,
            'provenance_score': float
        }
        """
        content_id = self.generate_content_id(content)
        
        # Check if we've seen this content before
        if content_id in self.hash_db:
            previous = self.hash_db[content_id]
            modification = self.detect_modifications(previous, content)
            
            return {
                'content_id': content_id,
                'original_source': previous.get('original', previous),
                'is_modified': True,
                'modifications': [modification],
                'version': previous.get('version', 0) + 1,
                'provenance_score': self.calculate_provenance_score(content, modification)
            }
        else:
            # New content
            self.hash_db[content_id] = {
                'content': content,
                'timestamp': datetime.now().isoformat(),
                'version': 0,
                'original': content
            }
            
            return {
                'content_id': content_id,
                'original_source': content,
                'is_modified': False,
                'modifications': [],
                'version': 0,
                'provenance_score': 1.0  # High score for original
            }
    
    def generate_content_id(self, content: Dict) -> str:
        """Generate unique ID for content"""
        content_str = str(content.get('text', '')) + str(content.get('image_hash', ''))
        return hashlib.md5(content_str.encode()).hexdigest()[:16]
    
    def detect_modifications(self, previous: Dict, current: Dict) -> Dict:
        """Detect modifications between versions"""
        modifications = []
        
        # Check text modifications
        if 'text' in previous.get('content', {}) and 'text' in current:
            prev_text = previous['content']['text']
            curr_text = current['text']
            
            if prev_text != curr_text:
                modifications.append({
                    'type': 'text_edit',
                    'similarity': self.text_similarity(prev_text, curr_text),
                    'diff': self.text_diff(prev_text, curr_text)
                })
        
        # Check image modifications
        if 'image_hash' in previous.get('content', {}) and 'image_path' in current:
            modifications.append({
                'type': 'image_edit',
                'similarity': self.image_similarity(
                    previous['content'].get('image_path'),
                    current['image_path']
                )
            })
        
        return {
            'timestamp': datetime.now().isoformat(),
            'changes': modifications,
            'modification_count': len(modifications)
        }
    
    def text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity"""
        from difflib import SequenceMatcher
        return SequenceMatcher(None, text1, text2).ratio()
    
    def text_diff(self, text1: str, text2: str) -> Dict:
        """Generate text diff"""
        from difflib import ndiff
        
        diff = list(ndiff(text1.split(), text2.split()))
        additions = sum(1 for d in diff if d.startswith('+ '))
        deletions = sum(1 for d in diff if d.startswith('- '))
        
        return {
            'additions': additions,
            'deletions': deletions,
            'total_changes': additions + deletions
        }
    
    def image_similarity(self, path1: str, path2: str) -> float:
        """Calculate image similarity using perceptual hash"""
        try:
            img1 = Image.open(path1)
            img2 = Image.open(path2)
            
            # Resize to same size
            size = (32, 32)
            img1 = img1.resize(size).convert('L')
            img2 = img2.resize(size).convert('L')
            
            # Generate hash
            hash1 = self.perceptual_hash(img1)
            hash2 = self.perceptual_hash(img2)
            
            # Calculate hamming distance
            distance = bin(hash1 ^ hash2).count('1')
            similarity = 1 - (distance / 64.0)
            
            return similarity
        except:
            return 0.5  # Default similarity
    
    def perceptual_hash(self, image: Image.Image) -> int:
        """Generate perceptual hash for image"""
        # Convert to grayscale and resize
        img = image.resize((8, 8), Image.LANCZOS).convert('L')
        
        # Calculate average
        pixels = list(img.getdata())
        avg = sum(pixels) / len(pixels)
        
        # Generate hash
        bits = ''.join(['1' if p > avg else '0' for p in pixels])
        return int(bits, 2)
    
    def calculate_provenance_score(self, content: Dict, 
                                  modification: Optional[Dict] = None) -> float:
        """Calculate provenance trust score"""
        score = 1.0
        
        if modification:
            # Deduct points for modifications
            for change in modification.get('changes', []):
                if change['type'] == 'text_edit':
                    score *= change.get('similarity', 0.5)
                elif change['type'] == 'image_edit':
                    score *= change.get('similarity', 0.3)
            
            # More modifications = lower score
            score *= max(0.1, 1.0 - (modification.get('modification_count', 0) * 0.1))
        
        return max(0.0, min(1.0, score))
    
    def get_provenance_graph(self, content_id: str) -> Dict:
        """Get full provenance graph for content"""
        if content_id not in self.hash_db:
            return {'error': 'Content not found'}
        
        versions = []
        current = self.hash_db[content_id]
        
        # Build version tree
        while current:
            versions.append({
                'version': current.get('version', 0),
                'timestamp': current.get('timestamp'),
                'content': current.get('content'),
                'provenance_score': self.calculate_provenance_score(current.get('content', {}))
            })
            
            # In a real system, we would follow parent pointers
            # For now, just return current version
            break
        
        return {
            'content_id': content_id,
            'versions': versions,
            'total_versions': len(versions),
            'root_version': versions[0] if versions else None,
            'latest_version': versions[-1] if versions else None
        }

# Singleton instance
content_tracker = ContentTracker()