"""
Cross-Platform Misinformation Intelligence System
API Routes - CLEAN VERSION with consistent endpoints
"""

import sys
import os
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import shutil
from datetime import datetime

# Import detectors
from detectors.text.fake_news_detector import fake_news_detector
from detectors.vision.deepfake_detector import deepfake_detector
from detectors.multimodal.clip_analyzer import clip_analyzer
from network_analysis.coordination_detector import coordination_detector
from provenance.content_tracker import content_tracker
from explainability.explainer import explainer
from config.settings import settings

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create temp directory for uploads
os.makedirs("temp", exist_ok=True)

# ============================================
# PUBLIC ENDPOINTS (NO /api/v1 PREFIX)
# ============================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Cross-Platform Misinformation Intelligence System",
        "version": settings.VERSION,
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/capabilities")
async def get_capabilities():
    """Get system capabilities"""
    return {
        'detectors': ['fake_news', 'deepfake', 'multimodal'],
        'analyzers': ['network', 'provenance'],
        'explainability': True,
        'multilingual': True,
        'platforms': ['twitter', 'facebook', 'instagram', 'tiktok', 'youtube', 'telegram'],
        'version': '1.0.0',
        'features': [
            'Fake News Detection',
            'Deepfake Detection',
            'Multimodal Consistency Check',
            'Network Coordination Analysis',
            'Content Provenance Tracking',
            'Explainable AI'
        ]
    }

# ============================================
# DETECTION ENDPOINTS (NO /api/v1 PREFIX)
# ============================================

@app.post("/detect/fake-news")
async def detect_fake_news(
    text: str = Form(...),
    language: str = Form("en")
):
    """Detect fake news in text"""
    try:
        result = fake_news_detector.predict(text, language)
        
        # Generate explanation
        explanation = explainer.generate_explanation(
            'fake_news',
            result,
            result['confidence']
        )
        
        # Track content provenance
        provenance = content_tracker.track_content({
            'text': text,
            'detection_result': result,
            'timestamp': datetime.now().isoformat()
        })
        
        return {
            'success': True,
            'detection': result,
            'explanation': explanation,
            'provenance': provenance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/detect/deepfake")
async def detect_deepfake(
    file: UploadFile = File(...),
    media_type: str = Form("image")
):
    """Detect deepfake in image or video"""
    file_path = None
    try:
        # Save uploaded file
        file_path = f"temp/{file.filename}"
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Analyze based on media type
        if media_type == "image":
            result = deepfake_detector.analyze_image(file_path)
        else:
            result = deepfake_detector.analyze_video(file_path)
        
        # Generate explanation
        explanation = explainer.generate_explanation(
            'deepfake',
            result,
            result['confidence']
        )
        
        # Track content
        provenance = content_tracker.track_content({
            'image_path': file_path,
            'detection_result': result
        })
        
        return {
            'success': True,
            'detection': result,
            'explanation': explanation,
            'provenance': provenance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up temp file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

@app.post("/detect/multimodal")
async def detect_multimodal(
    file: UploadFile = File(...),
    text: str = Form(...)
):
    """Check consistency between image and text"""
    file_path = None
    try:
        # Save image
        file_path = f"temp/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Check consistency
        result = clip_analyzer.check_consistency(file_path, text)
        
        return {
            'success': True,
            'analysis': result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up temp file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

# ============================================
# ANALYSIS ENDPOINTS (NO /api/v1 PREFIX)
# ============================================

@app.post("/analyze/network")
async def analyze_network(data: dict):
    """Analyze network for coordinated behavior"""
    try:
        posts = data.get('posts', [])
        timeframe = data.get('timeframe', 24)
        
        result = coordination_detector.find_coordinated_networks(posts, timeframe)
        
        # Generate explanation
        suspicion_score = 0
        if result.get('clusters') and len(result['clusters']) > 0:
            suspicion_score = result['clusters'][0].get('suspicion_score', 0)
        
        explanation = explainer.generate_explanation(
            'coordinated',
            result,
            suspicion_score
        )
        
        return {
            'success': True,
            'analysis': result,
            'explanation': explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# PROVENANCE ENDPOINTS (NO /api/v1 PREFIX)
# ============================================

@app.post("/provenance/track")
async def track_content(data: dict):
    """Track content provenance"""
    try:
        content = data.get('content', {})
        result = content_tracker.track_content(content)
        return {
            'success': True,
            'provenance': result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/provenance/{content_id}")
async def get_provenance(content_id: str):
    """Get provenance graph for content"""
    try:
        result = content_tracker.get_provenance_graph(content_id)
        return {
            'success': True,
            'provenance': result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# EXPLAINABILITY ENDPOINTS (NO /api/v1 PREFIX)
# ============================================

@app.post("/explain")
async def explain_detection(data: dict):
    """Generate explanation for detection result"""
    try:
        content_type = data.get('content_type')
        detection_result = data.get('detection_result')
        confidence = data.get('confidence', 0.5)
        
        result = explainer.generate_explanation(content_type, detection_result, confidence)
        
        return {
            'success': True,
            'explanation': result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))