"""Developer Assistant Module - Helps with coding tasks."""

from typing import Optional


class DeveloperAssistant:
    """Provides coding assistance including code generation and explanations."""

    CODE_TEMPLATES = {
        "web scraping": '''"""Web scraping script using requests and BeautifulSoup."""

import requests
from bs4 import BeautifulSoup


def scrape_website(url: str) -> dict:
    """Scrape content from a given URL.

    Args:
        url: The URL to scrape

    Returns:
        dict with title, paragraphs, and links
    """
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    return {
        "title": soup.title.string if soup.title else "",
        "paragraphs": [p.text for p in soup.find_all("p")],
        "links": [a.get("href") for a in soup.find_all("a", href=True)],
    }


if __name__ == "__main__":
    result = scrape_website("https://example.com")
    print(f"Title: {result['title']}")
    print(f"Found {len(result['paragraphs'])} paragraphs")
    print(f"Found {len(result['links'])} links")
''',
        "file handling": '''"""File handling utilities."""

from pathlib import Path


def read_file(filepath: str) -> str:
    """Read content from a file."""
    return Path(filepath).read_text(encoding="utf-8")


def write_file(filepath: str, content: str) -> None:
    """Write content to a file."""
    Path(filepath).write_text(content, encoding="utf-8")


def append_to_file(filepath: str, content: str) -> None:
    """Append content to a file."""
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(content)
''',
        "api": '''"""Simple REST API using Flask."""

from flask import Flask, jsonify, request

app = Flask(__name__)

items = []


@app.route("/items", methods=["GET"])
def get_items():
    """Get all items."""
    return jsonify(items)


@app.route("/items", methods=["POST"])
def create_item():
    """Create a new item."""
    data = request.get_json()
    items.append(data)
    return jsonify(data), 201


@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    """Get a single item."""
    if 0 <= item_id < len(items):
        return jsonify(items[item_id])
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
''',
        "data analysis": '''"""Data analysis script using pandas."""

import pandas as pd


def analyze_data(filepath: str) -> dict:
    """Perform basic data analysis on a CSV file.

    Args:
        filepath: Path to the CSV file

    Returns:
        dict with analysis results
    """
    df = pd.read_csv(filepath)

    return {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.to_dict(),
        "null_counts": df.isnull().sum().to_dict(),
        "description": df.describe().to_dict(),
    }


if __name__ == "__main__":
    results = analyze_data("data.csv")
    print(f"Dataset shape: {results['shape']}")
    print(f"Columns: {results['columns']}")
''',
        "machine learning": '''"""Basic machine learning pipeline."""

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


def train_model(X, y, test_size=0.2):
    """Train a Random Forest classifier.

    Args:
        X: Features
        y: Labels
        test_size: Test split ratio

    Returns:
        dict with model and metrics
    """
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_scaled, y_train)

    predictions = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, predictions)

    return {
        "model": model,
        "scaler": scaler,
        "accuracy": accuracy,
        "report": classification_report(y_test, predictions),
    }
''',
    }

    EXPLANATIONS = {
        "machine learning": {
            "en": "Machine Learning is a subset of Artificial Intelligence that enables systems to learn and improve from experience without being explicitly programmed. It uses algorithms to find patterns in data and make predictions or decisions.",
            "hi": "मशीन लर्निंग कृत्रिम बुद्धिमत्ता का एक उपसमूह है जो सिस्टम को स्पष्ट रूप से प्रोग्राम किए बिना अनुभव से सीखने और सुधार करने में सक्षम बनाता है।",
            "mr": "मशीन लर्निंग हा कृत्रिम बुद्धिमत्तेचा एक उपसंच आहे जो स्पष्टपणे प्रोग्राम न करता अनुभवातून शिकण्यास आणि सुधारण्यास सक्षम करतो.",
        },
        "blockchain": {
            "en": "Blockchain is a decentralized, distributed digital ledger that records transactions across multiple computers. Each block contains transaction data, a timestamp, and a cryptographic hash of the previous block, forming a chain.",
            "hi": "ब्लॉकचेन एक विकेंद्रीकृत, वितरित डिजिटल लेजर है जो कई कंप्यूटरों पर लेनदेन रिकॉर्ड करता है।",
            "mr": "ब्लॉकचेन हे एक विकेंद्रित, वितरित डिजिटल लेजर आहे जे अनेक संगणकांवर व्यवहार नोंदवते.",
        },
        "ai": {
            "en": "Artificial Intelligence (AI) is the simulation of human intelligence processes by computer systems. It includes learning, reasoning, problem-solving, perception, and language understanding.",
            "hi": "कृत्रिम बुद्धिमत्ता (AI) कंप्यूटर सिस्टम द्वारा मानव बुद्धि प्रक्रियाओं का अनुकरण है। इसमें सीखना, तर्क करना, समस्या-समाधान, धारणा और भाषा समझ शामिल है।",
            "mr": "कृत्रिम बुद्धिमत्ता (AI) म्हणजे संगणक प्रणालींद्वारे मानवी बुद्धिमत्ता प्रक्रियांचे अनुकरण. यामध्ये शिकणे, तर्क करणे, समस्या सोडवणे, आकलन आणि भाषा समजून घेणे समाविष्ट आहे.",
        },
    }

    def generate_code(self, description: str, language: str = "en") -> dict:
        """Generate code based on description.

        Args:
            description: Description of what code to generate
            language: Response language

        Returns:
            dict with 'code' and 'message'
        """
        desc_lower = description.lower()

        # Try to match a template
        for key, template in self.CODE_TEMPLATES.items():
            if key in desc_lower or any(word in desc_lower for word in key.split()):
                messages = {
                    "en": f"Here's a Python code template for {key}:",
                    "hi": f"यह रहा {key} के लिए Python कोड:",
                    "mr": f"हा {key} साठी Python कोड आहे:",
                }
                return {
                    "success": True,
                    "code": template,
                    "message": messages.get(language, messages["en"]),
                }

        # Generic response
        messages = {
            "en": f"I can help with code for: {description}. Try asking for web scraping, file handling, API, data analysis, or machine learning.",
            "hi": f"मैं {description} के लिए कोड में मदद कर सकता हूं। वेब स्क्रैपिंग, फाइल हैंडलिंग, API, डेटा एनालिसिस या मशीन लर्निंग के बारे में पूछें।",
            "mr": f"मी {description} साठी कोड मध्ये मदत करू शकतो. वेब स्क्रॅपिंग, फाइल हँडलिंग, API, डेटा ॲनालिसिस किंवा मशीन लर्निंग बद्दल विचारा.",
        }
        return {"success": False, "code": "", "message": messages.get(language, messages["en"])}

    def explain_topic(self, topic: str, language: str = "en") -> dict:
        """Explain a technical topic.

        Args:
            topic: Topic to explain
            language: Language for explanation
        """
        topic_lower = topic.lower().strip()

        for key, explanations in self.EXPLANATIONS.items():
            if key in topic_lower:
                explanation = explanations.get(language, explanations["en"])
                return {"success": True, "explanation": explanation}

        messages = {
            "en": f"I'll search for information about '{topic}' for you.",
            "hi": f"मैं '{topic}' के बारे में जानकारी खोजूंगा।",
            "mr": f"मी '{topic}' बद्दल माहिती शोधतो.",
        }
        return {"success": False, "explanation": messages.get(language, messages["en"])}
