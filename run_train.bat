@echo off
echo === Deepfake Detector — Training ===

REM Edit these paths to point to your dataset folders
set REAL_DIR=C:\Users\mubin\Downloads\archive\real_and_fake_face\training_real
set FAKE_DIR=C:\Users\mubin\Downloads\archive\real_and_fake_face\training_fake

python train.py --real "%REAL_DIR%" --fake "%FAKE_DIR%" --epochs 10 --batch 32 --finetune

echo.
echo Training complete. Run the app with:
echo   streamlit run app/app.py
pause
