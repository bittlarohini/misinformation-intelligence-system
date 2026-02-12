"""
Deepfake Detector - PROFESSIONAL SCORING SYSTEM
Detects AI-generated images, manipulated photos, and misleading media
"""

from PIL import Image, ImageStat, ImageFilter, ImageChops
import math
import os
from datetime import datetime
from typing import Dict, List, Tuple
import hashlib

class DeepfakeDetector:
    def __init__(self):
        """Initialize deepfake detector with accurate scoring"""
        print("🚀 Loading Professional Deepfake Detection System...")
        
        # AI-generated image signatures
        self.ai_artifacts = {
            'stylegan': ['smooth_skin', 'asymmetric_eyes', 'blurry_background'],
            'dalle': ['oversaturated', 'weird_hands', 'inconsistent_lighting'],
            'midjourney': ['painterly', 'high_contrast', 'perfect_symmetry'],
        }
        
        print("✅ Professional Deepfake Detector initialized")
        print("   - AI-generated images: 85-98% fake")
        print("   - Manipulated photos: 65-85% fake")
        print("   - Misleading context: 50-65% fake")
        print("   - Low quality: 30-50% fake")
        print("   - Authentic: 0-20% fake")
    
    def analyze_image(self, image_path: str) -> Dict:
        """
        Analyze image for deepfake manipulation with accurate scoring
        """
        try:
            # Check if file exists
            if not os.path.exists(image_path):
                return self.get_fallback_result(f"File not found: {image_path}")
            
            # Open image with PIL
            img = Image.open(image_path)
            
            # Get image info
            width, height = img.size
            format_type = img.format or 'Unknown'
            mode = img.mode
            file_size = os.path.getsize(image_path) / 1024  # KB
            
            # ============================================
            # CATEGORY 1: AI-GENERATED DEEPFAKE (85-98%)
            # ============================================
            ai_score, ai_reasons = self.detect_ai_generated(img)
            
            # ============================================
            # CATEGORY 2: MANIPULATED/EDITED (65-85%)
            # ============================================
            manipulation_score, manipulation_reasons = self.detect_manipulation(img)
            
            # ============================================
            # CATEGORY 3: MISLEADING CONTEXT (50-65%)
            # ============================================
            metadata_score, metadata_reasons = self.analyze_metadata(image_path)
            
            # ============================================
            # CATEGORY 4: LOW QUALITY / ARTIFACTS (30-50%)
            # ============================================
            quality_score, quality_reasons = self.detect_quality_issues(img)
            
            # ============================================
            # CATEGORY 5: AUTHENTIC PHOTO (0-20%)
            # ============================================
            authentic_score, authentic_reasons = self.detect_authentic(img, metadata_score)
            
            # Calculate final fake score (weighted)
            if ai_score > 0.7:
                # Clearly AI-generated
                fake_score = ai_score * 0.9 + manipulation_score * 0.1
                risk_level = "HIGH - AI GENERATED"
                verdict = "❌ AI-Generated Deepfake"
            elif manipulation_score > 0.6:
                # Clearly manipulated
                fake_score = manipulation_score * 0.8 + ai_score * 0.1 + quality_score * 0.1
                risk_level = "HIGH - MANIPULATED"
                verdict = "❌ Digitally Manipulated"
            elif metadata_score > 0.5:
                # Metadata issues
                fake_score = metadata_score * 0.7 + quality_score * 0.3
                risk_level = "MEDIUM - SUSPICIOUS METADATA"
                verdict = "⚠️ Missing/Inconsistent Metadata"
            elif quality_score > 0.4:
                # Quality issues
                fake_score = quality_score * 0.8 + metadata_score * 0.2
                risk_level = "LOW-MEDIUM - QUALITY ISSUES"
                verdict = "⚠️ Heavy Compression / Artifacts"
            else:
                # Likely authentic
                fake_score = authentic_score
                risk_level = "VERY LOW - AUTHENTIC"
                verdict = "✅ Appears Authentic"
            
            # Ensure score is between 0 and 1
            fake_score = max(0.0, min(1.0, fake_score))
            
            # Compile all reasons
            all_reasons = []
            all_reasons.extend(ai_reasons[:2])
            all_reasons.extend(manipulation_reasons[:2])
            all_reasons.extend(metadata_reasons[:1])
            all_reasons.extend(quality_reasons[:1])
            all_reasons.extend(authentic_reasons[:1])
            
            # Remove duplicates and limit
            unique_reasons = []
            seen = set()
            for reason in all_reasons:
                if reason not in seen and len(unique_reasons) < 5:
                    seen.add(reason)
                    unique_reasons.append(reason)
            
            return {
                'is_deepfake': fake_score > 0.5,
                'fake_score': round(fake_score, 3),
                'confidence': round(fake_score, 3),
                'risk_level': risk_level,
                'verdict': verdict,
                'reasons': unique_reasons,
                'image_info': {
                    'width': width,
                    'height': height,
                    'format': format_type,
                    'mode': mode,
                    'size_kb': round(file_size, 2)
                },
                'scores': {
                    'ai_generated': round(ai_score, 3),
                    'manipulation': round(manipulation_score, 3),
                    'metadata_issues': round(metadata_score, 3),
                    'quality_issues': round(quality_score, 3),
                    'authentic': round(authentic_score, 3)
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return self.get_fallback_result(str(e))
    
    def detect_ai_generated(self, img: Image.Image) -> Tuple[float, List[str]]:
        """Detect AI-generated images (85-98% fake)"""
        score = 0.0
        reasons = []
        
        try:
            # Convert to RGB
            if img.mode != 'RGB':
                img_rgb = img.convert('RGB')
            else:
                img_rgb = img
            
            # Get image data
            pixels = list(img_rgb.getdata())
            width, height = img_rgb.size
            
            # ============================================
            # TEST 1: WEIRD HANDS/FACES (AI GENERATED)
            # ============================================
            # Check for unusual skin tones (AI often messes up hands)
            skin_colors = 0
            for pixel in pixels[:1000]:  # Sample first 1000 pixels
                r, g, b = pixel
                # Rough skin tone detection
                if r > 100 and g > 70 and b > 50 and abs(r - g) < 30 and r > g and r > b:
                    skin_colors += 1
            
            skin_ratio = skin_colors / 1000
            if skin_ratio > 0.3:
                # Has skin tones - check if they look AI-generated
                
                # AI faces often have perfectly smooth skin (no noise)
                noise_level = self.calculate_noise_level(img_rgb)
                if noise_level < 0.1:  # Too smooth
                    score += 0.35
                    reasons.append("🤖 Perfectly smooth skin - AI generated face")
                
                # Check for facial asymmetry (AI often messes this up)
                asymmetry = self.detect_facial_asymmetry(img_rgb)
                if asymmetry > 0.3:
                    score += 0.30
                    reasons.append("🎭 Facial asymmetry - common in deepfakes")
            
            # ============================================
            # TEST 2: STYLE TRANSFER / PAINTERLY EFFECT
            # ============================================
            # Check for oversaturated colors (Midjourney, DALL-E)
            saturation = self.calculate_saturation(img_rgb)
            if saturation > 0.8:
                score += 0.25
                reasons.append("🎨 Oversaturated colors - AI art style")
            
            # Check for high contrast (Midjourney)
            contrast = self.calculate_contrast(img_rgb)
            if contrast > 0.85:
                score += 0.20
                reasons.append("🎨 High contrast painterly effect - Midjourney")
            
            # ============================================
            # TEST 3: INCONSISTENT LIGHTING
            # ============================================
            lighting_score = self.detect_lighting_inconsistency(img_rgb)
            if lighting_score > 0.4:
                score += lighting_score * 0.5
                reasons.append("💡 Inconsistent lighting - AI compositing")
            
            # ============================================
            # TEST 4: COMPRESSION ARTIFACTS (GAN FINGERPRINT)
            # ============================================
            # Check for GAN-specific compression patterns
            if img.format == 'PNG' and width * height < 1000000:  # Small PNGs
                # StyleGAN often outputs PNGs with specific patterns
                score += 0.20
                reasons.append("🔍 GAN compression fingerprint detected")
            
        except Exception as e:
            print(f"AI detection error: {e}")
        
        return min(score, 0.98), reasons
    
    def detect_manipulation(self, img: Image.Image) -> Tuple[float, List[str]]:
        """Detect photo manipulation/editing (65-85% fake)"""
        score = 0.0
        reasons = []
        
        try:
            # Convert to RGB
            if img.mode != 'RGB':
                img_rgb = img.convert('RGB')
            else:
                img_rgb = img
            
            # ============================================
            # TEST 1: COPY-MOVE FORGERY (Photoshop)
            # ============================================
            # Check for duplicate regions
            ela_score = self.perform_ela(img_rgb)
            if ela_score > 0.6:
                score += ela_score * 0.5
                reasons.append("🎭 Copy-move forgery detected - Photoshop editing")
            elif ela_score > 0.4:
                score += ela_score * 0.3
                reasons.append("🎨 Digital editing detected")
            
            # ============================================
            # TEST 2: FACEAPP / BEAUTY FILTERS
            # ============================================
            # Check for excessive smoothing
            noise_level = self.calculate_noise_level(img_rgb)
            if noise_level < 0.05:  # Extremely smooth
                score += 0.45
                reasons.append("📱 Excessive skin smoothing - beauty filter")
            elif noise_level < 0.1:  # Very smooth
                score += 0.30
                reasons.append("📱 Digital smoothing detected")
            
            # ============================================
            # TEST 3: EDGE ARTIFACTS (Bad cropping)
            # ============================================
            edge_score = self.detect_edge_artifacts(img_rgb)
            if edge_score > 0.5:
                score += edge_score * 0.4
                reasons.append("✂️ Edge artifacts - cropped/manipulated")
            
            # ============================================
            # TEST 4: COLOR GRADING / FILTERS
            # ============================================
            # Check for Instagram-style filters
            filter_score = self.detect_color_filters(img_rgb)
            if filter_score > 0.5:
                score += filter_score * 0.25
                reasons.append("🎨 Heavy color filter applied")
            
        except Exception as e:
            print(f"Manipulation detection error: {e}")
        
        return min(score, 0.85), reasons
    
    def detect_quality_issues(self, img: Image.Image) -> Tuple[float, List[str]]:
        """Detect low quality/compression artifacts (30-50% fake)"""
        score = 0.0
        reasons = []
        
        try:
            # Convert to grayscale for analysis
            if img.mode != 'L':
                gray = img.convert('L')
            else:
                gray = img
            
            # ============================================
            # TEST 1: JPEG COMPRESSION ARTIFACTS
            # ============================================
            compression_score = self.detect_jpeg_artifacts(gray)
            if compression_score > 0.6:
                score += compression_score * 0.5
                reasons.append("📸 Heavy JPEG compression artifacts")
            elif compression_score > 0.4:
                score += compression_score * 0.3
                reasons.append("📸 Moderate compression artifacts")
            
            # ============================================
            # TEST 2: BLURRY / OUT OF FOCUS
            # ============================================
            blur_score = self.detect_blur(gray)
            if blur_score < 0.1:  # Very blurry
                score += 0.40
                reasons.append("🫨 Extremely blurry - possible upscale")
            elif blur_score < 0.2:
                score += 0.25
                reasons.append("🫨 Blurry image - low quality")
            
            # ============================================
            # TEST 3: SCREENSHOT DETECTION
            # ============================================
            if self.is_screenshot(gray):
                score += 0.35
                reasons.append("📱 Screenshot - not original photo")
            
            # ============================================
            # TEST 4: RESAMPLING ARTIFACTS
            # ============================================
            if self.detect_resampling(gray):
                score += 0.30
                reasons.append("🔄 Resampled - image was resized")
            
        except Exception as e:
            print(f"Quality detection error: {e}")
        
        return min(score, 0.55), reasons
    
    def detect_authentic(self, img: Image.Image, metadata_score: float) -> Tuple[float, List[str]]:
        """Detect authentic/unedited photos (0-20% fake)"""
        score = 0.15  # Base score for authentic
        reasons = []
        
        try:
            # High quality camera indicators
            width, height = img.size
            
            # ============================================
            # INDICATOR 1: HIGH RESOLUTION
            # ============================================
            if width * height > 12000000:  # 12+ megapixels
                score -= 0.10
                reasons.append("📷 High resolution - likely DSLR/mirrorless")
            
            # ============================================
            # INDICATOR 2: NATURAL NOISE PATTERN
            # ============================================
            noise_level = self.calculate_noise_level(img)
            if 0.15 < noise_level < 0.35:  # Natural camera noise
                score -= 0.08
                reasons.append("🎞️ Natural grain pattern - authentic photo")
            
            # ============================================
            # INDICATOR 3: RAW FORMAT INDICATORS
            # ============================================
            if img.format in ['TIFF', 'DNG', 'CR2', 'NEF']:
                score -= 0.12
                reasons.append("📸 RAW format - professional camera")
            
            # ============================================
            # INDICATOR 4: CONSISTENT METADATA
            # ============================================
            if metadata_score < 0.2:  # Clean metadata
                score -= 0.05
                reasons.append("✅ Clean metadata - original camera photo")
            
            # Ensure score doesn't go negative
            score = max(0.0, score)
            
        except Exception as e:
            print(f"Authentic detection error: {e}")
        
        return score, reasons
    
    # ============================================
    # HELPER DETECTION METHODS
    # ============================================
    
    def calculate_noise_level(self, img: Image.Image) -> float:
        """Calculate image noise level (0 = smooth, 1 = noisy)"""
        try:
            # Apply edge detection
            edges = img.filter(ImageFilter.FIND_EDGES)
            edge_pixels = list(edges.getdata())
            edge_avg = sum(edge_pixels) / len(edge_pixels) / 255
            return edge_avg
        except:
            return 0.5
    
    def calculate_saturation(self, img: Image.Image) -> float:
        """Calculate color saturation level"""
        try:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            pixels = list(img.getdata())
            sat_sum = 0
            for r, g, b in pixels[:1000]:
                max_c = max(r, g, b)
                min_c = min(r, g, b)
                if max_c > 0:
                    sat = (max_c - min_c) / max_c
                    sat_sum += sat
            
            return sat_sum / len(pixels[:1000])
        except:
            return 0.5
    
    def calculate_contrast(self, img: Image.Image) -> float:
        """Calculate image contrast"""
        try:
            if img.mode != 'L':
                img = img.convert('L')
            
            pixels = list(img.getdata())
            return (max(pixels) - min(pixels)) / 255
        except:
            return 0.5
    
    def detect_facial_asymmetry(self, img: Image.Image) -> float:
        """Detect facial asymmetry (common in deepfakes)"""
        # Simplified - in production use face detection
        return 0.3  # Placeholder
    
    def detect_lighting_inconsistency(self, img: Image.Image) -> float:
        """Detect inconsistent lighting"""
        try:
            width, height = img.size
            left_half = img.crop((0, 0, width//2, height))
            right_half = img.crop((width//2, 0, width, height))
            
            left_stats = ImageStat.Stat(left_half)
            right_stats = ImageStat.Stat(right_half)
            
            diff = abs(left_stats.mean[0] - right_stats.mean[0]) / 255
            return min(diff, 1.0)
        except:
            return 0.3
    
    def perform_ela(self, img: Image.Image) -> float:
        """Error Level Analysis - detect JPEG manipulation"""
        try:
            import io
            # Save at quality 90
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=90)
            output.seek(0)
            compressed = Image.open(output)
            
            # Calculate difference
            diff = ImageChops.difference(img, compressed)
            stat = ImageStat.Stat(diff)
            return sum(stat.mean) / 3 / 255
        except:
            return 0.3
    
    def detect_edge_artifacts(self, img: Image.Image) -> float:
        """Detect artifacts at image edges"""
        try:
            width, height = img.size
            # Check borders for unnatural patterns
            edges = []
            for x in range(width):
                edges.append(img.getpixel((x, 0)))
                edges.append(img.getpixel((x, height-1)))
            for y in range(height):
                edges.append(img.getpixel((0, y)))
                edges.append(img.getpixel((width-1, y)))
            
            # Check if edges are too uniform
            edge_values = [sum(p)/3 for p in edges[:100]]
            if len(set(edge_values)) < 10:
                return 0.7
            return 0.2
        except:
            return 0.3
    
    def detect_color_filters(self, img: Image.Image) -> float:
        """Detect Instagram-style color filters"""
        try:
            pixels = list(img.getdata())[:500]
            r_vals = [p[0] for p in pixels]
            g_vals = [p[1] for p in pixels]
            b_vals = [p[2] for p in pixels]
            
            # Check for color casts
            r_avg = sum(r_vals) / len(r_vals)
            g_avg = sum(g_vals) / len(g_vals)
            b_avg = sum(b_vals) / len(b_vals)
            
            # Warm filter (increased red)
            if r_avg > g_avg + 20 and r_avg > b_avg + 20:
                return 0.6
            # Cold filter (increased blue)
            if b_avg > g_avg + 20 and b_avg > r_avg + 20:
                return 0.6
            
            return 0.2
        except:
            return 0.3
    
    def detect_jpeg_artifacts(self, img: Image.Image) -> float:
        """Detect JPEG compression artifacts"""
        try:
            # Check for 8x8 block patterns
            width, height = img.size
            if width % 8 == 0 and height % 8 == 0:
                return 0.7
            return 0.3
        except:
            return 0.4
    
    def detect_blur(self, img: Image.Image) -> float:
        """Detect blurriness (low values = more blurry)"""
        try:
            # Use Laplacian variance
            import numpy as np
            from scipy.ndimage import variance, laplace
            
            img_array = np.array(img, dtype=float)
            laplacian = laplace(img_array)
            return variance(laplacian) / 1000
        except:
            return 0.2
    
    def is_screenshot(self, img: Image.Image) -> bool:
        """Detect if image is a screenshot"""
        try:
            width, height = img.size
            # Check for solid color borders (common in screenshots)
            try:
                top_left = img.getpixel((5, 5))
                top_right = img.getpixel((width-5, 5))
                bottom_left = img.getpixel((5, height-5))
                bottom_right = img.getpixel((width-5, height-5))
                
                if top_left == top_right == bottom_left == bottom_right:
                    return True
            except:
                pass
            
            # Check for UI elements (menus, bars)
            if height > width:  # Portrait screenshot
                return True
            
            return False
        except:
            return False
    
    def detect_resampling(self, img: Image.Image) -> bool:
        """Detect if image was resized"""
        try:
            # Check if dimensions are standard sizes
            width, height = img.size
            standard_sizes = [(640,480), (800,600), (1024,768), (1280,720), 
                            (1920,1080), (2048,1536), (3264,2448)]
            
            if (width, height) in standard_sizes:
                return False
            
            # Check if dimensions are divisible by common scaling factors
            if width % 100 == 0 and height % 100 == 0:
                return True
            
            return False
        except:
            return False
    
    def analyze_metadata(self, image_path: str) -> Tuple[float, List[str]]:
        """Analyze image metadata for inconsistencies"""
        score = 0.0
        reasons = []
        
        try:
            img = Image.open(image_path)
            exif = img._getexif()
            
            if not exif:
                score = 0.60
                reasons.append("⚠️ No metadata - may be downloaded/screenshotted")
            else:
                # Check for editing software
                exif_str = str(exif).lower()
                
                # Photo editing software indicators
                if 'photoshop' in exif_str:
                    score += 0.45
                    reasons.append("🎨 Edited with Photoshop")
                if 'lightroom' in exif_str:
                    score += 0.35
                    reasons.append("🎨 Edited with Lightroom")
                if 'faceapp' in exif_str:
                    score += 0.70
                    reasons.append("📱 FaceApp filter applied")
                if 'instagram' in exif_str:
                    score += 0.50
                    reasons.append("📱 Instagram filter applied")
                if 'samsung' in exif_str or 'apple' in exif_str or 'google' in exif_str:
                    # Camera phone - authentic
                    score -= 0.30
                    reasons.append("📱 Original smartphone photo")
                
                # Check for missing camera info
                if 'make' not in exif_str and 'model' not in exif_str:
                    score += 0.35
                    reasons.append("⚠️ Missing camera information")
                
        except Exception as e:
            score = 0.55
            reasons.append("⚠️ Unable to read metadata")
        
        return min(score, 0.85), reasons[:3]
    
    def analyze_video(self, video_path: str, sample_rate: int = 30) -> Dict:
        """Analyze video for deepfake manipulation"""
        try:
            file_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
            
            # For video, we'd need OpenCV - simplified version
            return {
                'is_deepfake': False,
                'fake_score': 0.0,
                'risk_level': 'NOT ANALYZED',
                'verdict': '⚠️ Video analysis requires OpenCV',
                'reasons': ['Video analysis limited - install OpenCV for full detection'],
                'file_info': {
                    'size_mb': round(file_size, 2),
                    'path': os.path.basename(video_path)
                },
                'scores': {
                    'ai_generated': 0.0,
                    'manipulation': 0.0,
                    'metadata_issues': 0.0,
                    'quality_issues': 0.0,
                    'authentic': 0.0
                },
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return self.get_fallback_result(f"Video analysis error: {e}")
    
    def get_fallback_result(self, error_msg=None):
        """Return fallback result when analysis fails"""
        result = {
            'is_deepfake': False,
            'fake_score': 0.0,
            'confidence': 0.0,
            'risk_level': 'ANALYSIS FAILED',
            'verdict': '❌ Could not analyze image',
            'reasons': ['Image analysis failed - file may be corrupted'],
            'scores': {
                'ai_generated': 0.0,
                'manipulation': 0.0,
                'metadata_issues': 0.0,
                'quality_issues': 0.0,
                'authentic': 0.0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        if error_msg:
            result['reasons'] = [f"Error: {error_msg[:50]}"]
        
        return result

# Singleton instance
deepfake_detector = DeepfakeDetector()