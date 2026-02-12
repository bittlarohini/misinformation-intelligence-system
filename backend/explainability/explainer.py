import numpy as np
from typing import Dict, List, Any
import json
from datetime import datetime

class Explainer:
    def __init__(self):
        """Initialize explainer for model decisions"""
        self.explanation_templates = {
            'fake_news': {
                'high': "This content appears to be fabricated. {reasons}",
                'medium': "Several indicators suggest this may be misinformation. {reasons}",
                'low': "Minor suspicious elements detected. {reasons}"
            },
            'deepfake': {
                'high': "This media has been digitally manipulated. {reasons}",
                'medium': "Potential manipulation detected. {reasons}",
                'low': "Subtle artifacts suggest possible editing. {reasons}"
            },
            'coordinated': {
                'high': "This is part of a coordinated campaign. {reasons}",
                'medium': "Accounts show suspicious coordination patterns. {reasons}",
                'low': "Some accounts appear connected. {reasons}"
            }
        }
    
    def generate_explanation(self, 
                            content_type: str,
                            detection_result: Dict,
                            confidence: float) -> Dict:
        """
        Generate human-readable explanation for detection
        
        Returns:
        {
            'summary': str,
            'detailed_explanation': str,
            'key_evidence': list,
            'confidence_level': str,
            'visual_explanations': list,
            'recommendations': list
        }
        """
        # Determine confidence level
        if confidence >= 0.8:
            level = 'high'
        elif confidence >= 0.6:
            level = 'medium'
        else:
            level = 'low'
        
        # Extract reasons from detection result
        reasons = self.extract_reasons(detection_result, content_type)
        
        # Generate summary using template
        template = self.explanation_templates.get(
            content_type, 
            {'high': 'Suspicious content detected. {reasons}'}
        ).get(level, 'Content flagged. {reasons}')
        
        summary = template.format(reasons=reasons['short'])
        
        # Generate detailed explanation
        detailed = self.generate_detailed_explanation(
            content_type, detection_result, reasons
        )
        
        # Extract key evidence
        key_evidence = self.extract_key_evidence(detection_result)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(
            content_type, level, detection_result
        )
        
        return {
            'summary': summary,
            'detailed_explanation': detailed,
            'key_evidence': key_evidence,
            'confidence_level': level,
            'confidence_score': confidence,
            'visual_explanations': self.generate_visual_explanations(detection_result),
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat()
        }
    
    def extract_reasons(self, detection_result: Dict, content_type: str) -> Dict:
        """Extract human-readable reasons from detection result"""
        reasons_short = []
        reasons_long = []
        
        if content_type == 'fake_news':
            if 'suspicious_segments' in detection_result:
                for seg in detection_result.get('suspicious_segments', [])[:3]:
                    reasons_short.append(f"Contains {seg['reason'].lower()}")
                    reasons_long.append(
                        f"'{seg['text']}' - {seg['reason']} pattern detected"
                    )
            
            if 'features' in detection_result:
                features = detection_result['features']
                if features.get('exclamation_count', 0) > 3:
                    reasons_short.append("Excessive exclamation marks")
                if features.get('capital_ratio', 0) > 0.3:
                    reasons_short.append("Unusual capitalization")
                    
        elif content_type == 'deepfake':
            if 'artifacts' in detection_result:
                for artifact in detection_result.get('artifacts', [])[:2]:
                    reasons_short.append(artifact['description'].lower())
                    reasons_long.append(
                        f"{artifact['description']} ({artifact['severity']} severity)"
                    )
            
            if 'metadata_analysis' in detection_result:
                meta = detection_result['metadata_analysis']
                if meta.get('suspicious', False):
                    reasons_short.append("suspicious metadata")
                    reasons_long.append(f"Metadata issues: {', '.join(meta.get('reasons', []))}")
                    
        elif content_type == 'coordinated':
            if 'clusters' in detection_result:
                for cluster in detection_result.get('clusters', [])[:1]:
                    reasons_short.append(
                        f"coordinated group of {cluster['size']} accounts"
                    )
                    reasons_long.append(
                        f"Cluster {cluster['cluster_id']} has {cluster['size']} "
                        f"accounts with suspicious coordination score "
                        f"{cluster['suspicion_score']:.2f}"
                    )
        
        return {
            'short': ' '.join(reasons_short[:3]),
            'long': reasons_long,
            'all': reasons_short
        }
    
    def generate_detailed_explanation(self, 
                                     content_type: str,
                                     detection_result: Dict,
                                     reasons: Dict) -> str:
        """Generate detailed markdown-formatted explanation"""
        explanation = []
        
        explanation.append(f"## {content_type.replace('_', ' ').title()} Analysis")
        explanation.append("")
        
        # Confidence
        confidence = detection_result.get('confidence', 0)
        explanation.append(f"**Confidence:** {confidence:.1%}")
        explanation.append("")
        
        # Reasons
        if reasons['long']:
            explanation.append("**Evidence:**")
            for reason in reasons['long'][:5]:
                explanation.append(f"- {reason}")
            explanation.append("")
        
        # Technical details
        explanation.append("**Technical Indicators:**")
        
        if content_type == 'fake_news':
            if 'features' in detection_result:
                f = detection_result['features']
                explanation.append(f"- Sentiment score: {f.get('sentiment_score', 0):.2f}")
                explanation.append(f"- URL count: {f.get('url_count', 0)}")
                explanation.append(f"- Hashtag count: {f.get('hashtag_count', 0)}")
                
        elif content_type == 'deepfake':
            if 'face_regions' in detection_result:
                explanation.append(
                    f"- {len(detection_result.get('face_regions', []))} faces analyzed"
                )
            if 'manipulation_score' in detection_result:
                explanation.append(
                    f"- Manipulation score: {detection_result['manipulation_score']:.2f}"
                )
        
        return '\n'.join(explanation)
    
    def extract_key_evidence(self, detection_result: Dict) -> List[Dict]:
        """Extract key evidence items for display"""
        evidence = []
        
        # Extract suspicious segments
        if 'suspicious_segments' in detection_result:
            for seg in detection_result['suspicious_segments'][:3]:
                evidence.append({
                    'type': 'text_pattern',
                    'content': seg['text'],
                    'reason': seg['reason'],
                    'severity': 'high'
                })
        
        # Extract artifacts
        if 'artifacts' in detection_result:
            for art in detection_result['artifacts'][:2]:
                evidence.append({
                    'type': 'visual_artifact',
                    'content': art['description'],
                    'severity': art.get('severity', 'medium')
                })
        
        # Extract coordination evidence
        if 'clusters' in detection_result:
            for cluster in detection_result['clusters'][:1]:
                evidence.append({
                    'type': 'network_pattern',
                    'content': f"Coordinated cluster of {cluster['size']} users",
                    'score': cluster['suspicion_score'],
                    'severity': 'high' if cluster['suspicion_score'] > 0.7 else 'medium'
                })
        
        return evidence
    
    def generate_visual_explanations(self, detection_result: Dict) -> List[Dict]:
        """Generate visual explanation data for frontend"""
        visuals = []
        
        # For deepfakes - heatmap data
        if 'face_regions' in detection_result and detection_result['face_regions']:
            for face in detection_result['face_regions'][:1]:
                visuals.append({
                    'type': 'face_heatmap',
                    'bbox': face['bbox'],
                    'score': face.get('manipulation_score', 0.5)
                })
        
        # For network - graph data
        if 'graph_data' in detection_result:
            visuals.append({
                'type': 'network_graph',
                'data': detection_result['graph_data']
            })
        
        return visuals
    
    def generate_recommendations(self, 
                                content_type: str,
                                confidence_level: str,
                                detection_result: Dict) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if content_type == 'fake_news':
            if confidence_level in ['high', 'medium']:
                recommendations.append("🔴 Flag as misinformation")
                recommendations.append("📢 Add fact-check label")
                recommendations.append("🔍 Reduce algorithmic amplification")
            else:
                recommendations.append("🟡 Monitor for further signals")
                recommendations.append("📝 Add context note")
                
        elif content_type == 'deepfake':
            if confidence_level == 'high':
                recommendations.append("🔴 Remove manipulated media")
                recommendations.append("🚫 Block uploader's video privileges")
                recommendations.append("📋 Document as synthetic media")
            else:
                recommendations.append("🟡 Require disclosure of AI generation")
                recommendations.append("🔍 Verify source credibility")
                
        elif content_type == 'coordinated':
            if confidence_level == 'high':
                recommendations.append("🔴 Flag coordinated network")
                recommendations.append("👥 Shadowban suspicious accounts")
                recommendations.append("🔍 Investigate network manually")
            else:
                recommendations.append("🟡 Monitor account behavior")
                recommendations.append("🔒 Rate-limit content from these users")
        
        return recommendations[:3]  # Top 3 recommendations

# Singleton instance
explainer = Explainer()