import json
from datasets import Dataset
from trl import SFTConfig, SFTTrainer
from unsloth import FastLanguageModel
from bugsmith.config import ROOT, load_config
from bugsmith.model import load
from bugsmith.prompts import answer, messages

cfg = load_config()
model, tok = load(cfg)
model = FastLanguageModel.get_peft_model(
    model, r=cfg["lora_r"], lora_alpha=cfg["lora_r"], use_gradient_checkpointing="unsloth",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    random_state=cfg["seed"])

def text(r):
    chat = messages(r["code"], r["bug_type"]) + [{"role": "assistant", "content": answer(r["buggy"])}]
    return {"text": tok.apply_chat_template(chat, tokenize=False, enable_thinking=False)}

rows = [json.loads(l) for l in open(ROOT / "data/processed/train.jsonl")]
data = Dataset.from_list([text(r) for r in rows])
SFTTrainer(model=model, processing_class=tok, train_dataset=data, args=SFTConfig(
    output_dir="outputs/checkpoints", dataset_text_field="text", max_length=cfg["max_seq_length"],
    per_device_train_batch_size=cfg["batch_size"], gradient_accumulation_steps=cfg["grad_accum"],
    num_train_epochs=cfg["epochs"], learning_rate=cfg["learning_rate"], fp16=True,
    logging_steps=10, save_strategy="epoch", report_to=cfg["report_to"], seed=cfg["seed"])).train()
model.save_pretrained(cfg["adapter_dir"])
tok.save_pretrained(cfg["adapter_dir"])
