@echo off
echo ========================================
echo Setting up Misinformation Intelligence System
echo ========================================
echo.

echo Step 1: Uninstalling old PyTorch...
pip uninstall torch torchvision torchaudio -y

echo.
echo Step 2: Installing PyTorch 2.4.0...
pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cpu

echo.
echo Step 3: Installing Transformers (compatible version)...
pip install transformers==4.35.0

echo.
echo Step 4: Installing OpenCV...
pip install opencv-python==4.8.0.74

echo.
echo Step 5: Installing LIME and SHAP...
pip install lime shap

echo.
echo Step 6: Installing other dependencies...
pip install fastapi uvicorn python-multipart python-dotenv
pip install pillow numpy pandas scikit-learn networkx
pip install matplotlib seaborn requests
pip install redis sqlalchemy alembic joblib

echo.
echo Step 7: Creating __init__.py files...
python -c "import os; [os.makedirs(d, exist_ok=True) or open(os.path.join(d, '__init__.py'), 'a').close() for d in ['', 'api', 'detectors', 'detectors/text', 'detectors/vision', 'detectors/multimodal', 'network_analysis', 'provenance', 'explainability', 'config']]"

echo.
echo ========================================
echo Setup Complete! 
echo ========================================
echo.
echo To run the server:
echo   cd D:\detector
echo   python -m backend.run
echo.
pause