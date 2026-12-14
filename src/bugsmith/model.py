"""Model loading and generation (needs a GPU)."""
from .prompts import extract, messages

def load(cfg, adapter=False):
    from unsloth import FastLanguageModel
    name = cfg["adapter_dir"] if adapter else cfg["base_model"]
    model, tok = FastLanguageModel.from_pretrained(
        model_name=name, max_seq_length=cfg["max_seq_length"], load_in_4bit=True)
    return model, getattr(tok, "tokenizer", tok)

def generate(model, tok, code, bug_type, cfg, few_shot=False):
    text = tok.apply_chat_template(messages(code, bug_type, few_shot), tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    inputs = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    out = model.generate(**inputs, max_new_tokens=cfg["max_new_tokens"], do_sample=False)
    return extract(tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))
