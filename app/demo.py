import gradio as gr
from bugsmith.config import load_config
from bugsmith.data import sample_items
from bugsmith.model import generate, load
from bugsmith.mutate import BUG_TYPES

cfg = load_config()
model, tok = load(cfg, adapter=True)
functions = {i["id"]: i["code"] for i in sample_items()}

def plant(name, bug):
    return generate(model, tok, functions[name], bug, cfg)

gr.Interface(plant, [gr.Dropdown(list(functions), label="Function"),
                     gr.Dropdown(BUG_TYPES, label="Bug type")],
             gr.Code(language="python", label="Find the bug"), title="Bug Smith").launch()
