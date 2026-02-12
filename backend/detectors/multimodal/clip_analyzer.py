"""
CLIP Analyzer - NO PyTorch dependency!
Pure Python rule-based image-text consistency checker
"""

from PIL import Image
import re
from typing import Dict, Union
from datetime import datetime

class CLIPAnalyzer:
    def __init__(self):
        """Initialize CLIP analyzer without PyTorch"""
        print("🚀 Loading CLIP Analyzer (No PyTorch Mode)...")
        
        # Common image-text mismatches
        self.image_keywords = {
            'photo': ['photo', 'photograph', 'picture', 'image', 'shot', 'snapshot'],
            'screenshot': ['screenshot', 'screen capture', 'screen shot'],
            'meme': ['meme', 'funny', 'joke', 'humor'],
            'document': ['document', 'pdf', 'letter', 'contract', 'form'],
            'graph': ['graph', 'chart', 'diagram', 'plot', 'infographic'],
            'illustration': ['illustration', 'drawing', 'sketch', 'cartoon', 'art'],
            'selfie': ['selfie', 'self-portrait', 'self portrait'],
            'logo': ['logo', 'brand', 'emblem'],
            'screenshot_text': ['twitter', 'facebook', 'instagram', 'tweet', 'post', 'message']
        }
        
        self.text_indicators = {
            'photo': ['photo', 'photograph', 'picture', 'image', 'camera', 'lens'],
            'video': ['video', 'footage', 'clip', 'recording', 'live'],
            'screenshot': ['screenshot', 'screen', 'capture'],
            'document': ['document', 'pdf', 'file', 'attachment'],
            'graph': ['graph', 'chart', 'statistics', 'data shows', 'according to'],
        }
        
        print("✅ CLIP Analyzer initialized successfully (Pure Python)")
    
    def check_consistency(self, image: Union[str, Image.Image], text: str) -> Dict:
        """
        Check if image and text are consistent using rule-based approach
        
        Returns:
        {
            'is_consistent': bool,
            'similarity_score': float,
            'explanation': str,
            'issues': list
        }
        """
        try:
            # Load image
            if isinstance(image, str):
                img = Image.open(image)
            else:
                img = image
            
            # Analyze image
            image_features = self.analyze_image(img)
            
            # Analyze text
            text_features = self.analyze_text(text)
            
            # Check consistency
            consistency_score, issues = self.calculate_consistency(image_features, text_features)
            
            # Generate explanation
            explanation = self.generate_explanation(consistency_score, issues)
            
            return {
                'is_consistent': consistency_score > 0.6,
                'similarity_score': round(consistency_score, 3),
                'explanation': explanation,
                'issues': issues[:3],  # Top 3 issues
                'image_type': image_features.get('type', 'unknown'),
                'text_type': text_features.get('type', 'unknown'),
                'method': 'rule_based',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error in CLIP analysis: {e}")
            return self.fallback_check(text)
    
    def analyze_image(self, img: Image.Image) -> Dict:
        """Analyze image characteristics"""
        features = {}
        
        # Get image properties
        width, height = img.size
        format_type = img.format if img.format else 'Unknown'
        mode = img.mode
        
        features['size'] = (width, height)
        features['format'] = format_type
        features['mode'] = mode
        features['is_square'] = abs(width - height) < max(width, height) * 0.1
        features['is_portrait'] = height > width
        features['is_landscape'] = width > height
        
        # Detect image type based on properties
        if width < 800 and height < 800:
            features['likely_type'] = 'thumbnail'
        elif format_type == 'GIF':
            features['likely_type'] = 'animation'
        elif mode == 'L' or mode == '1':
            features['likely_type'] = 'grayscale'
        elif mode == 'RGBA':
            features['likely_type'] = 'transparent'
        else:
            features['likely_type'] = 'photo'
        
        # Try to detect if it's a screenshot
        # (This is a simple heuristic - screenshots often have solid color regions)
        try:
            # Convert to RGB for analysis
            if img.mode != 'RGB':
                img_rgb = img.convert('RGB')
            else:
                img_rgb = img
            
            # Sample colors from corners
            corners = [
                img_rgb.getpixel((5, 5)),
                img_rgb.getpixel((width-5, 5)),
                img_rgb.getpixel((5, height-5)),
                img_rgb.getpixel((width-5, height-5))
            ]
            
            # Check if corners are similar (common in screenshots)
            corner_colors = set(corners)
            if len(corner_colors) <= 2:
                features['likely_type'] = 'screenshot'
        except:
            pass
        
        return features
    
    def analyze_text(self, text: str) -> Dict:
        """Analyze text for media references"""
        features = {}
        text_lower = text.lower()
        
        # Detect mentioned media types
        mentioned_types = []
        
        for media_type, keywords in self.text_indicators.items():
            for keyword in keywords:
                if keyword in text_lower:
                    mentioned_types.append(media_type)
                    break
        
        features['mentioned_types'] = list(set(mentioned_types))[:3]
        features['primary_type'] = mentioned_types[0] if mentioned_types else 'unknown'
        
        # Check for specific patterns
        features['has_url'] = bool(re.search(r'http[s]?://', text_lower))
        features['has_hashtag'] = bool(re.search(r'#\w+', text))
        features['has_mention'] = bool(re.search(r'@\w+', text))
        features['word_count'] = len(text.split())
        
        return features
    
    def calculate_consistency(self, image_features: Dict, text_features: Dict) -> tuple:
        """Calculate consistency score between image and text"""
        score = 0.7  # Start neutral
        issues = []
        
        image_type = image_features.get('likely_type', 'unknown')
        text_types = text_features.get('mentioned_types', [])
        
        # Check for direct mismatches
        if text_types:
            if 'screenshot' in text_types and image_type != 'screenshot':
                score -= 0.3
                issues.append("Text mentions screenshot but image doesn't appear to be one")
            elif 'photo' in text_types and image_type not in ['photo', 'thumbnail']:
                score -= 0.2
                issues.append("Text mentions photo but image may be illustration/screenshot")
            elif 'graph' in text_types and image_type not in ['screenshot', 'thumbnail']:
                score -= 0.2
                issues.append("Text mentions graph but image doesn't appear to contain data visualization")
            elif 'document' in text_types and image_type == 'photo':
                score -= 0.2
                issues.append("Text mentions document but image appears to be photo")
        
        # Check size expectations
        if 'photo' in text_types and image_features.get('is_square', False):
            score -= 0.1
            issues.append("Text mentions photo but image is square (more typical of profile pictures)")
        
        # Check for social media mentions
        if text_features.get('has_hashtag') or text_features.get('has_mention'):
            if image_type != 'screenshot':
                score -= 0.1
                issues.append("Text has social media elements but image is not a screenshot")
        
        # Ensure score is in valid range
        score = max(0.1, min(0.95, score))
        
        return score, issues
    
    def generate_explanation(self, score: float, issues: list) -> str:
        """Generate human-readable explanation"""
        if score > 0.8:
            return "✅ Image and text appear consistent"
        elif score > 0.6:
            return "⚠️ Image and text are somewhat consistent" + (f" Issues: {'; '.join(issues[:2])}" if issues else "")
        elif score > 0.4:
            return "⚠️⚠️ Image and text show inconsistencies: " + '; '.join(issues[:2])
        else:
            return "❌ Image and text are significantly inconsistent: " + '; '.join(issues[:2])
    
    def fallback_check(self, text: str) -> Dict:
        """Fallback when image analysis fails"""
        return {
            'is_consistent': True,
            'similarity_score': 0.7,
            'explanation': "⚠️ Unable to analyze image thoroughly, basic text analysis performed",
            'issues': ["Limited image analysis available"],
            'image_type': 'unknown',
            'text_type': self.analyze_text(text).get('primary_type', 'unknown'),
            'method': 'fallback',
            'timestamp': datetime.now().isoformat()
        }

# Singleton instance
clip_analyzer = CLIPAnalyzer()