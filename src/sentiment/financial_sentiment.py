
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

model_path = "ProsusAI/finbert"

tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)

def predict_sentiment(text):

    inputs = tokenizer(
        text,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors="pt"
    )

    with torch.no_grad():
        output = model(**inputs)

    probabilities = torch.nn.functional.softmax(
        output.logits,
        dim=-1
    )[0]

    highest_score = torch.argmax(probabilities).item()

    sentiment_label = model.config.id2label[highest_score]
    confidence = probabilities[highest_score].item()

    return {
        "sentiment": sentiment_label,
        "confidence": confidence
    }


if __name__ == "__main__":

    headlines = [
        "Gold prices surge as investors seek safe-haven assets.",
        "Gold prices fall amid expectations of higher interest rates.",
        "Gold prices remain unchanged ahead of the central bank announcement."
    ]

    for item in headlines:

        result = predict_sentiment(item)

        print("Headline:", item)
        print("Sentiment:", result["sentiment"])
        print(f"Confidence: {result['confidence']:.4f}\n")
