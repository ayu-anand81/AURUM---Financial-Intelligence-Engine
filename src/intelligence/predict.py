from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

model_path = "models/financial_event_model"

tokenizer = AutoTokenizer. from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path, num_labels=20)

model.eval()

labels = [
    "Analyst Update",
    "Fed / Central Banks",
    "Company / Product News",
    "Treasuries / Corporate Debt",
    "Dividend",
    "Earnings",
    "Energy / Oil",
    "Financials",
    "Currencies",
    "General News / Opinion",
    "Gold / Metals / Materials",
    "IPO",
    "Legal / Regulation",
    "M&A / Investments",
    "Macro",
    "Markets",
    "Politics",
    "Personnel Change",
    "Stock Commentary",
    "Stock Movement"
]

def predict_event(text):
    input = tokenizer(
        text,
        padding="max_length",
        truncation=True,    
        max_length=200,
        return_tensors="pt",
    )

    with torch.no_grad():
        outputs = model(**input)

    probabilities = torch.softmax(outputs.logits, dim=-1)

    # Find the category with the highest probability
    predicted_id = probabilities.argmax(dim=-1).item()
    confidence = probabilities[0][predicted_id].item()

    return {
        "News" : text,
        "Category" : labels[predicted_id],
        "Confidence Percentage" : round(confidence, 5),
    }


if __name__ == "__main__":
    news = "Gold prices rise as the Federal Reserve signals interest rate cuts."

    result = predict_event(news)
    print(result)
