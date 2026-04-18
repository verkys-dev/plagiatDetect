# dataset_builder.py

from datasets import load_dataset
import pandas as pd
import re

# Nettoyage simple du texte
def clean_text(text):
    text = re.sub(r"\s+", " ", text)  # supprime espaces multiples
    text = re.sub(r"[^\w\s.,;:!?()«»\-']", "", text)  # garde ponctuation de base
    return text.strip().lower()

def build_dataset(max_samples=500):
    # 1. Chargement des datasets
    finefrench = load_dataset("legmlai/finefrench-v1", split=f"train[:{max_samples}]")
    opusparcus = load_dataset("GEM/opusparcus", "fr.100", split=f"train[:{max_samples}]")
    ema = load_dataset("datasets-CNRS/ema-ecrits-scolaires", split=f"train[:{max_samples}]")

    # 2. Prétraitement
    fine_texts = [clean_text(sample['text']) for sample in finefrench if 'text' in sample]
    opus_pairs = [(clean_text(sample['sentence1']), clean_text(sample['sentence2'])) for sample in opusparcus if 'sentence1' in sample]
    ema_texts = [clean_text(sample['text']) for sample in ema if 'text' in sample]

    # 3. Données plagiées (paraphrases de Opusparcus)
    plagiarized_df = pd.DataFrame(opus_pairs, columns=["text", "text_plagiarized"])
    plagiarized_df["label"] = 1

    # 4. Données non plagiées (FineFrench + EMA)
    n = len(plagiarized_df)
    non_plagiarized_texts = fine_texts[:n] + ema_texts[:n]
    original_df = pd.DataFrame(non_plagiarized_texts, columns=["text"])
    original_df["text_plagiarized"] = None
    original_df["label"] = 0

    # 5. Fusion
    full_dataset = pd.concat([plagiarized_df, original_df], ignore_index=True)
    return full_dataset
