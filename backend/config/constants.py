# Platform types
PLATFORMS = ["twitter", "facebook", "instagram", "tiktok", "youtube", "telegram"]

# Content types
CONTENT_TYPES = ["text", "image", "video", "audio", "multimodal"]

# Misinformation categories
MISINFO_CATEGORIES = {
    "fake_news": "Fabricated news article",
    "deepfake": "AI-manipulated media", 
    "coordinated": "Coordinated disinformation campaign",
    "misleading": "Misleading context",
    "satire": "Satire/parody",
    "hoax": "Deliberate hoax"
}

# Confidence levels
CONFIDENCE_LEVELS = {
    "very_low": 0.0,
    "low": 0.3,
    "medium": 0.6,
    "high": 0.8,
    "very_high": 0.95
}

# Model paths
MODEL_PATHS = {
    "fake_news": "models/trained_models/fake_news_bert.pth",
    "deepfake": "models/trained_models/deepfake_xception.h5",
    "clip": "models/trained_models/clip_model"
}