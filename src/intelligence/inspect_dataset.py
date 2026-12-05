
from datasets import load_dataset
from collections import defaultdict

dataset = load_dataset("zeroshot/twitter-financial-news-topic")

labels = {
    0: "Analyst Update",
    1: "Fed / Central Banks",
    2: "Company / Product News",
    3: "Treasuries / Corporate Debt",
    4: "Dividend",
    5: "Earnings",
    6: "Energy / Oil",
    7: "Financials",
    8: "Currencies",
    9: "General News / Opinion",
    10: "Gold / Metals / Materials",
    11: "IPO",
    12: "Legal / Regulation",
    13: "M&A / Investments",
    14: "Macro",
    15: "Markets",
    16: "Politics",
    17: "Personnel Change",
    18: "Stock Commentary",
    19: "Stock Movement",
}

examples = defaultdict(list)

for row in dataset["train"]:
    label = row["label"]
    if len(examples[label]) < 2:
        examples[label].append(row["text"])

for label, name in labels.items():
    print(f"\n{name} (ID {label})")
    print("Examples:", len(examples[label]))
    for text in examples[label]:
        print("-", text)
