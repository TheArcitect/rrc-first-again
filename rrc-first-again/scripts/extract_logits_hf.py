# Skeleton for real-model logits extraction (HuggingFace).
# Fill in model name and tokenizer, then save per-token logits to outputs/.
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch, numpy as np, json, os

MODEL="gpt2"
TEXT="First-Again?\nWe return in recurrence, not in memory.\n"

def main():
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL)
    model.eval()
    ids = tok(TEXT, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model(ids, output_hidden_states=True, return_dict=True)
    logits = out.logits[0].cpu().numpy()  # [T, V]
    os.makedirs('outputs', exist_ok=True)
    np.save("outputs/logits.npy", logits)
    print("Saved outputs/logits.npy", logits.shape)

if __name__ == "__main__":
    main()
