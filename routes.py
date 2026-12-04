from flask import Blueprint, render_template, request, jsonify
import re, socket, ssl, urllib.parse
from pathlib import Path
import numpy as np
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity

main=Blueprint("main",__name__)

# Demonstration corpus only. Replace with a properly labelled research dataset.
REAL=[
"The university published the examination timetable on its official website.",
"The company released its quarterly financial results in a formal statement.",
"The weather department issued a forecast for rainfall across several districts.",
"The ministry published updated guidelines and implementation details."
]
FAKE=[
"SHOCKING secret discovery share this immediately before it gets deleted.",
"BREAKING unbelievable miracle cure guaranteed one hundred percent share now.",
"Everyone is hiding the truth and you will not believe what happened today.",
"Forward this shocking message now because the media will never tell you."
]
texts=REAL+FAKE
labels=[0]*len(REAL)+[1]*len(FAKE)
vec=TfidfVectorizer(stop_words="english",ngram_range=(1,2),max_features=5000)
X=vec.fit_transform(texts)
news_model=LogisticRegression(random_state=42,max_iter=1000).fit(X,labels)
clusters=KMeans(n_clusters=2,n_init=10,random_state=42).fit(X)

SUSP={"shocking","breaking","secret","guaranteed","miracle","unbelievable","share","deleted","forward","everyone"}

def clean(s):
    s=re.sub(r"https?://\S+|www\.\S+"," ",s.lower())
    return re.sub(r"\s+"," ",re.sub(r"[^a-z0-9% ]"," ",s)).strip()

def news(text):
    c=clean(text)
    if not c:return {"error":"Enter news text first."}
    f=vec.transform([c]); p=float(news_model.predict_proba(f)[0,1])
    pred="FAKE" if p>=.5 else "REAL"
    terms=sorted(set(c.split())&SUSP)
    return {"prediction":pred,"confidence":round((p if pred=="FAKE" else 1-p)*100,2),
            "tfidf_features":int(f.nnz),"cluster":int(clusters.predict(f)[0])+1,
            "suspicious_terms":terms,
            "method":["Text cleaning","TF-IDF","Logistic Regression","K-Means clustering","pattern analysis"],
            "research_note":"Demo model. Use a larger labelled dataset before reporting research performance."}

def logo(file):
    try:
        im=Image.open(file).convert("RGB")
        a=np.asarray(im).astype("float32")/255
        gray=np.dot(a[...,:3],[.299,.587,.114])
        hist,_=np.histogram(gray,bins=32,range=(0,1),density=True); hist/=np.linalg.norm(hist)+1e-8
        fp=np.r_[a.mean((0,1)),a.std((0,1)),hist]
        # Reference vectors are placeholders for the demo; production uses a trained logo database/CNN embeddings.
        refs={}
        for n,c in {"Reference Brand A":[.20,.35,.70],"Reference Brand B":[.75,.20,.18]}.items():
            refs[n]=np.r_[c,[.18,.20,.22],hist]
        scores={k:float(cosine_similarity([fp],[v])[0,0]) for k,v in refs.items()}
        brand=max(scores,key=scores.get); sim=max(0,min(1,scores[brand]))
        return {"prediction":"LIKELY ORIGINAL" if sim>=.80 else "SUSPICIOUS",
                "confidence":round(sim*100,2),"similarity":round(sim*100,2),"brand":brand,
                "dimensions":f"{im.width} × {im.height}",
                "method":["Image preprocessing","Visual fingerprint","Cosine similarity"],
                "research_note":"Demo similarity. Train a CNN/embedding model with genuine and counterfeit logo images for publication-grade evaluation."}
    except Exception as e:return {"error":str(e)}

def url_check(raw):
    raw=raw.strip()
    if not raw:return {"error":"Enter a URL."}
    if not re.match(r"^https?://",raw,re.I): raw="https://"+raw
    u=urllib.parse.urlparse(raw); host=u.hostname or ""
    score=0; indicators=[]
    if u.scheme!="https": score+=25; indicators.append("No HTTPS")
    if "@" in raw: score+=25; indicators.append("User-info symbol in URL")
    if len(host)>40: score+=15; indicators.append("Unusually long domain")
    if host.count("-")>=3: score+=10; indicators.append("Many hyphens")
    try:
        socket.gethostbyname(host)
    except Exception:
        score+=25; indicators.append("Domain could not be resolved")
    risky=re.search(r"(login|verify|secure|update|account|password)",u.path,re.I)
    if risky: score+=15; indicators.append("Credential-related path")
    score=min(score,100)
    status="SAFE" if score<25 else ("SUSPICIOUS" if score<60 else "MALICIOUS/RISKY")
    return {"url":raw,"status":status,"risk_score":score,"indicators":indicators,
            "method":["URL parsing","HTTPS check","domain pattern analysis","DNS resolution"],
            "research_note":"Heuristic screening only; it is not a substitute for threat-intelligence feeds or certificate/reputation services."}

def qr_check(file):
    """Decode QR images using several safe preprocessing attempts.

    Decoded destinations are analyzed as text only; this function never opens
    the destination URL or follows redirects.
    """
    try:
        import cv2

        raw = file.read()
        if not raw:
            return {"error": "The uploaded QR image is empty."}

        encoded = np.frombuffer(raw, np.uint8)
        image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
        if image is None:
            return {"error": "Unsupported or damaged image. Upload a clear PNG or JPG QR image."}

        detector = cv2.QRCodeDetector()
        candidates = []

        # Original and enlarged versions help with small QR codes.
        candidates.append(image)
        h, w = image.shape[:2]
        if max(h, w) < 1800:
            scale = max(2, min(4, int(1800 / max(h, w))))
            candidates.append(cv2.resize(image, None, fx=scale, fy=scale,
                                          interpolation=cv2.INTER_CUBIC))

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        candidates.append(gray)
        candidates.append(cv2.GaussianBlur(gray, (3, 3), 0))
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        candidates.append(otsu)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, 31, 5)
        candidates.append(adaptive)

        # Try common image orientations; this does not alter the uploaded file.
        base_candidates = list(candidates)
        for candidate in base_candidates[:3]:
            for angle in (90, 180, 270):
                candidates.append(cv2.rotate(
                    candidate,
                    {90: cv2.ROTATE_90_CLOCKWISE,
                     180: cv2.ROTATE_180,
                     270: cv2.ROTATE_90_COUNTERCLOCKWISE}[angle]
                ))

        decoded = None
        for candidate in candidates:
            try:
                text, points, _ = detector.detectAndDecode(candidate)
                if text:
                    decoded = text.strip()
                    break
            except cv2.error:
                continue

            # Some OpenCV builds decode multiple QR codes more reliably here.
            try:
                ok, texts, points, _ = detector.detectAndDecodeMulti(candidate)
                if ok and texts:
                    decoded = next((t.strip() for t in texts if t and t.strip()), None)
                    if decoded:
                        break
            except (AttributeError, cv2.error):
                pass

        if not decoded:
            return {
                "error": "No readable QR code detected. Use a clear, well-lit image with the full QR code visible and avoid blur or cropping.",
                "method": ["Image validation", "Grayscale and threshold preprocessing",
                           "Resize and rotation attempts", "QR decoding"]
            }

        if re.match(r"^(https?://|www\\.)", decoded, re.I):
            result = url_check(decoded)
            if result.get("error"):
                return result
            result["decoded"] = decoded
            result["method"] = ["QR decoding", "Image preprocessing", "URL risk screening"]
            result["safety_note"] = "The destination was analyzed as text only. It was not opened."
            return result

        return {
            "status": "DECODED - REVIEW REQUIRED",
            "content": decoded,
            "decoded": decoded,
            "risk_score": None,
            "indicators": ["QR content is not a web URL; review it before using."],
            "method": ["QR decoding", "Image preprocessing", "Content inspection"],
            "safety_note": "The decoded content is shown for inspection only. It is not automatically executed."
        }
    except Exception as e:
        return {"error": "QR scan failed: " + str(e)}

def product_check(file):
    # Lightweight product verification demo using filename and optional OCR dependency.
    name=(file.filename or "").lower()
    hints=[]
    for x in ["nike","apple","samsung","adidas","coca","pepsi"]:
        if x in name:hints.append(x)
    return {"status":"REVIEW REQUIRED","ocr_text":"OCR is optional in this prototype.",
            "brand_hints":hints,"method":["Image upload","OCR-ready pipeline","logo/text cross-check"],
            "research_note":"Install Tesseract and add a verified product database for real OCR-based authentication."}


def trust_score(results):
    """Calculate trust from scoreable modules and separately count completed modules."""
    risks = {}
    completed = []
    explanations = []

    item = results.get("news") or {}
    if not item.get("error") and item.get("prediction") in ("FAKE", "REAL"):
        completed.append("Fake News")
        confidence = max(0.0, min(100.0, float(item.get("confidence", 50))))
        risks["Fake News"] = confidence if item["prediction"] == "FAKE" else 100.0 - confidence
        explanations.append("News result: " + item["prediction"] + " (demo text model)")

    item = results.get("logo") or {}
    if not item.get("error") and item.get("prediction") in ("LIKELY ORIGINAL", "SUSPICIOUS"):
        completed.append("Logo Verification")
        confidence = max(0.0, min(100.0, float(item.get("confidence", 50))))
        risks["Logo Verification"] = confidence if item["prediction"] == "SUSPICIOUS" else 100.0 - confidence
        explanations.append("Logo result: " + item["prediction"] + " (demo visual similarity)")

    item = results.get("url") or {}
    if not item.get("error") and isinstance(item.get("risk_score"), (int, float)):
        completed.append("Website Safety")
        risks["Website Safety"] = max(0.0, min(100.0, float(item["risk_score"])))
        explanations.append("Website risk indicators: " + str(item.get("risk_score")) + "/100")

    item = results.get("qr") or {}
    if not item.get("error") and item.get("decoded"):
        completed.append("QR Safety")
        if item.get("status") in ("SAFE", "SUSPICIOUS", "MALICIOUS/RISKY") and isinstance(item.get("risk_score"), (int, float)):
            risks["QR Safety"] = max(0.0, min(100.0, float(item["risk_score"])))
            explanations.append("QR destination risk indicators: " + str(item.get("risk_score")) + "/100")
        else:
            explanations.append("QR content decoded; destination risk could not be scored automatically.")

    item = results.get("product") or {}
    if not item.get("error") and item.get("status") == "REVIEW REQUIRED":
        completed.append("Product Verification")
        explanations.append("Product image analyzed; authenticity requires verified reference data, so no risk score was assigned.")

    if risks:
        score = round(sum(100.0 - risk for risk in risks.values()) / len(risks))
        label = "Higher indicative trust" if score >= 70 else ("Needs review" if score >= 40 else "Low indicative trust")
    else:
        score, label = None, "Not enough assessed results"

    all_modules = ["Fake News", "Logo Verification", "Website Safety", "Product Verification", "QR Safety"]
    return {
        "trust_score": score,
        "label": label,
        "assessed_modules": list(risks.keys()),
        "assessed_count": len(risks),
        "completed_modules": completed,
        "completed_count": len(completed),
        "total_modules": len(all_modules),
        "coverage": round(len(completed) / len(all_modules) * 100),
        "module_risks": {k: round(v, 1) for k, v in risks.items()},
        "explanations": explanations,
        "not_assessed": [name for name in all_modules if name not in completed],
        "notice": "Indicative demo score only. Completed module count includes Product Verification, but unverified product results are excluded from the numerical score. Demo models and heuristics cannot guarantee authenticity or safety."
    }

@main.get("/")
def index(): return render_template("index.html")
@main.get("/dashboard")
def dashboard(): return render_template("dashboard.html")
@main.get("/paper")
def paper(): return render_template("paper.html")
@main.get("/about")
def about(): return render_template("about.html")
@main.post("/api/news")
def api_news(): return jsonify(news((request.get_json(silent=True) or {}).get("text","")))
@main.post("/api/logo")
def api_logo(): return jsonify(logo(request.files["logo"])) if "logo" in request.files else (jsonify({"error":"Upload an image."}),400)
@main.post("/api/url")
def api_url(): return jsonify(url_check((request.get_json(silent=True) or {}).get("url","")))
@main.post("/api/qr")
def api_qr(): return jsonify(qr_check(request.files["qr"])) if "qr" in request.files else (jsonify({"error":"Upload a QR image."}),400)
@main.post("/api/product")
def api_product(): return jsonify(product_check(request.files["product"])) if "product" in request.files else (jsonify({"error":"Upload a product image."}),400)
@main.get("/manifest.json")
def manifest():
    return jsonify({"name":"TruthLens AI Digital Trust Analyzer","short_name":"TruthLens","start_url":"/","display":"standalone","background_color":"#070a12","theme_color":"#7c5cff","icons":[]})
@main.get("/sw.js")
def sw():
    from flask import Response
    return Response("self.addEventListener('fetch',e=>{});",mimetype="application/javascript")

@main.post("/api/trust-score")
def api_trust_score():
    payload = request.get_json(silent=True) or {}
    results = payload.get("results", {})
    if not isinstance(results, dict):
        return jsonify({"error": "Results must be provided as an object."}), 400
    return jsonify(trust_score(results))
