# TruthLens AI Digital Trust Analyzer - Dashboard/About Update

This version updates the existing TruthLens Flask web app with:

- Top navigation: Verify, Dashboard, About
- Dashboard redesigned around “What do you want to verify?”
- Five clickable verification cards: Fake News, Logo, Website Safety, Product, QR Safety
- Research Pipeline removed from the main dashboard
- About page added with the TruthLens AI description and module overview
- Existing verification APIs and DMT/ML demo backend retained

## Run

```bash
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000


## Updated build: QR Safety and Trust Score module count

### Run on Windows
1. Extract this ZIP file.
2. Open the extracted `TruthLens_AI_Digital_Trust_Analyzer_UPDATED` folder in VS Code.
3. Open Terminal in VS Code.
4. (Optional but recommended) Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\\Scripts\\Activate.ps1
   ```
5. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
6. Start the app:
   ```powershell
   python run.py
   ```
7. Open `http://127.0.0.1:5000` in your browser.

### What changed
- QR scanning now validates the uploaded image and tries original, enlarged, grayscale,
  thresholded, and rotated image versions before returning a clear error.
- Decoded QR URLs are checked as text; the app does not automatically open them.
- Product Verification is included in `completed_count` and dashboard coverage when its
  image analysis returns successfully.
- Product Verification remains excluded from the numerical trust-score average because
  this prototype does not authenticate products against a verified product database.
- The dashboard distinguishes completed module count from modules with a numeric risk score.

### Important limitations
This is a demonstration prototype. QR URL checks are heuristic and cannot guarantee safety.
Product image analysis currently provides filename-based brand hints only; it does not prove
that a product is genuine or counterfeit. Use trusted sources before making safety decisions.
