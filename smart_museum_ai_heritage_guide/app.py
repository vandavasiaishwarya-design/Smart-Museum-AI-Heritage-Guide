import os
import re
import io
import base64
from urllib.parse import urljoin

import requests
import qrcode
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-for-deployment")
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")

# Demo records only. Replace these examples with verified museum catalogue data.
OBJECTS = {
    "copper-coin": {
        "id": "copper-coin",
        "name": "Ancient Copper Coin",
        "period": "Period not verified",
        "origin": "Origin not verified",
        "used_for": "Usage details need to be confirmed from reliable catalogue sources.",
        "importance": "Its historical importance should be established using museum or scholarly references.",
        "description": "A sample record used to demonstrate the website. The details below are placeholders, not verified historical facts.",
        "sources": ["Demo placeholder record"],
    },
    "bronze-sculpture": {
        "id": "bronze-sculpture",
        "name": "Bronze Sculpture",
        "period": "Period not verified",
        "origin": "Origin not verified",
        "used_for": "Usage details need to be confirmed from reliable catalogue sources.",
        "importance": "Its historical importance should be established using museum or scholarly references.",
        "description": "A sample record used to demonstrate the website. The details below are placeholders, not verified historical facts.",
        "sources": ["Demo placeholder record"],
    },
    "ancient-pottery": {
        "id": "ancient-pottery",
        "name": "Ancient Pottery",
        "period": "Period not verified",
        "origin": "Origin not verified",
        "used_for": "Usage details need to be confirmed from reliable catalogue sources.",
        "importance": "Its historical importance should be established using museum or scholarly references.",
        "description": "A sample record used to demonstrate the website. The details below are placeholders, not verified historical facts.",
        "sources": ["Demo placeholder record"],
    },
}

def ask_gemini(prompt):
    """Generate an answer using OpenRouter."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return None

    endpoint = "https://openrouter.ai/api/v1/chat/completions"

    try:
        response = requests.post(
            endpoint,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=35
        )

        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    except Exception as e:
        print("OpenRouter error:", e)
        return None

def simple_catalogue_analysis(source_a, source_b):
    """Transparent offline demo: keeps each source separate instead of inventing a merged history."""
    def clean(text):
        return re.sub(r"\s+", " ", text).strip()

    a, b = clean(source_a), clean(source_b)
    if not a or not b:
        return {
            "summary": "Please provide text from both catalogues to compare them.",
            "shared": [],
            "differences": ["A comparison needs two source texts."],
            "source_a": a or "No text supplied.",
            "source_b": b or "No text supplied.",
            "mode": "Offline demo",
        }

    # Extract sentence-level snippets for a transparent source-by-source view.
    def sentences(text):
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 15]

    sa, sb = sentences(a), sentences(b)
    words_a = set(re.findall(r"[a-zA-Z]{4,}", a.lower()))
    words_b = set(re.findall(r"[a-zA-Z]{4,}", b.lower()))
    common = sorted(words_a & words_b)
    shared = [f"Both sources mention related terms such as: {', '.join(common[:8])}." ] if common else [
        "The texts do not share enough repeated terms to identify a common point automatically."
    ]
    differences = []
    if sa:
        differences.append("Source A says: " + sa[0])
    if sb:
        differences.append("Source B says: " + sb[0])
    if not differences:
        differences.append("No clear sentence-level differences could be extracted.")
    summary = (
        "This is an automatic text-organising demo, not a verified historical conclusion. "
        "Review the source excerpts below before using the information. The system keeps the two accounts separate "
        "when it cannot establish that they agree."
    )
    return {
        "summary": summary,
        "shared": shared,
        "differences": differences,
        "source_a": a,
        "source_b": b,
        "mode": "Offline demo",
    }

@app.route("/")
def home():
    return render_template("index.html", objects=OBJECTS.values())

@app.route("/object/<object_id>")
def artifact(object_id):
    item = OBJECTS.get(object_id)
    if not item:
        flash("Object not found.", "error")
        return redirect(url_for("home"))
    return render_template("artifact.html", item=item)

@app.route("/qr/<object_id>")
def qr_page(object_id):
    item = OBJECTS.get(object_id)
    if not item:
        flash("Object not found.", "error")
        return redirect(url_for("home"))
    relative = url_for("artifact", object_id=object_id)
    target = (PUBLIC_BASE_URL + relative) if PUBLIC_BASE_URL else request.url_root.rstrip("/") + relative
    image = qrcode.make(target)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    qr_data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return render_template("qr.html", item=item, qr_data=qr_data, target=target,
                           local_only=not bool(PUBLIC_BASE_URL))

@app.route("/catalogue-analysis", methods=["GET", "POST"])
def catalogue_analysis():
    result = None
    if request.method == "POST":
        source_a = request.form.get("source_a", "").strip()
        source_b = request.form.get("source_b", "").strip()
        if not source_a or not source_b:
            flash("Please paste text from both catalogue sources.", "error")
        else:
            prompt = f"""
You are assisting a museum visitor. Compare the two supplied catalogue excerpts.
Use ONLY the information in these excerpts. Do not add outside facts or guess.
Return these headings: Concise overview, Points both sources agree on, Differences between the accounts, What remains uncertain, Source A, Source B.
Clearly label claims by source. If the excerpts do not support a conclusion, say so.
Keep the overview concise and suitable for a general museum visitor.

SOURCE A:
{source_a}

SOURCE B:
{source_b}
"""
            ai_text = ask_gemini(prompt)
            result = simple_catalogue_analysis(source_a, source_b)
            if ai_text:
                result["ai_report"] = ai_text
                result["mode"] = "Gemini AI"
    return render_template("analysis.html", result=result)

@app.route("/ask", methods=["POST"])
def ask():
    object_id = request.form.get("object_id", "")
    question = request.form.get("question", "").strip()
    item = OBJECTS.get(object_id)
    if not item:
        return {"answer": "I could not find that museum object. Please open its information page again."}, 404
    if not question:
        return {"answer": "Please type a question about this object."}
    context = f"""
Object: {item['name']}
Period: {item['period']}
Origin: {item['origin']}
Past use: {item['used_for']}
Importance: {item['importance']}
Description: {item['description']}
Sources: {', '.join(item['sources'])}
Visitor question: {question}

Answer using only the context above. If the answer is not available, clearly say that the record does not contain enough verified information. Do not invent facts.
"""
    answer = ask_gemini(context)
    if not answer:
        answer = (
            "This demo record does not contain enough verified historical information to answer that question. "
            "Please check the listed museum catalogue references or add verified object details. "
            "If a Gemini API key is configured, the chatbot can generate a context-based answer."
        )
    return {"answer": answer}

if __name__ == "__main__":
    app.run(debug=True)
