
from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import TrainingArguments, Trainer
from sklearn.metrics import accuracy_score, f1_score
from pathlib import Path
import numpy as np

# 1. Load the dataset
dataset = load_dataset("zeroshot/twitter-financial-news-topic")

train_dataset = dataset["train"]
validation_dataset = dataset["validation"]

# 2. Load the tokenizer
model_name = "distilbert-base-uncased"
tokenizer = AutoTokenizer.from_pretrained(model_name)


# 3. Tokenize the news text
def tokenize_func(examples):
    return tokenizer(
        examples["text"],
        padding="max_length",
        truncation=True,
        max_length=200,
    )


train_dataset = train_dataset.map(tokenize_func, batched=True)
validation_dataset = validation_dataset.map(tokenize_func, batched=True)

# 4. Prepare the datasets for PyTorch
columns = ["input_ids", "attention_mask", "label"]

train_dataset.set_format(type="torch", columns=columns)
validation_dataset.set_format(type="torch", columns=columns)

# 5. Load the classification model
model = AutoModelForSequenceClassification.from_pretrained(
    model_name,
    num_labels=20,
)

# 6. Calculate evaluation metrics
def compute_metrics(pred):
    logits = pred.predictions
    labels = pred.label_ids

    # Some models return predictions as a tuple
    if isinstance(logits, tuple):
        logits = logits[0]

    predictions = np.argmax(logits, axis=-1)

    return {
        "accuracy": accuracy_score(labels, predictions),
        "f1_weighted": f1_score(
            labels, predictions, average="weighted"
        ),
    }


# 7. Configure training
output_dir = "models/financial_event_model"

training_args = TrainingArguments(
    output_dir = output_dir,
    eval_strategy = "epoch",
    save_strategy = "epoch",
    learning_rate = 2e-5,
    per_device_train_batch_size = 8,
    per_device_eval_batch_size = 8,
    num_train_epochs=5,
    weight_decay=0.01,
    load_best_model_at_end = True,
    metric_for_best_model="f1_weighted",
    logging_steps=100,
    report_to="none",
)

# 8. Set up the Trainer
trainer = Trainer(
    model = model,
    args = training_args,
    train_dataset = train_dataset,
    eval_dataset = validation_dataset,
    compute_metrics = compute_metrics,
)

# 9. Train the model
trainer.train()

# 10. Evaluate the model
print("\nValidation results:")
results = trainer.evaluate()
print(results)

# 11. Save the trained model and tokenizer
save_path = Path(output_dir)
save_path.mkdir(parents=True, exist_ok=True)

trainer.save_model(str(save_path))
tokenizer.save_pretrained(str(save_path))

print(f"\nModel and tokenizer saved to: {save_path.resolve()}")
