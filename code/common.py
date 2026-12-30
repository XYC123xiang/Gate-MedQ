# -*- coding: utf-8 -*-
"""Shared utilities for the MML-2026 MedQConflict experiments."""
import os
import json
import math
from pathlib import Path

import torch
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROC_DIR = PROJECT_ROOT / "data" / "processed"
OUT_DIR = PROJECT_ROOT / "experiments"

MODEL_ID = "Qwen/Qwen2.5-VL-3B-Instruct"


def resolve_image(record):
    dataset = record.get("dataset", "")
    base = RAW_DIR / ("slake" if dataset == "slake" else "vqa_rad")
    rel = str(record["image"]).replace("\\", "/")
    p = base / rel
    if not p.exists():
        raise FileNotFoundError(str(p))
    return p


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def build_messages(image, question, answer=None):
    user = {
        "role": "user",
        "content": [
            {"type": "image", "image": image},
            {"type": "text", "text": question},
        ],
    }
    msgs = [user]
    if answer is not None:
        msgs.append({"role": "assistant", "content": [{"type": "text", "text": str(answer)}]})
    return msgs


def make_labels(input_ids, tokenizer):
    """Labels only for tokens after the last '<|im_start|>assistant\\n'."""
    hdr = tokenizer.encode("<|im_start|>assistant\n", add_special_tokens=False)
    ids = input_ids.tolist()
    idx = None
    for i in range(len(ids) - len(hdr) + 1):
        if ids[i:i + len(hdr)] == hdr:
            idx = i
    labels = input_ids.clone()
    if idx is None:
        labels[:] = -100
        return labels
    labels[:idx + len(hdr)] = -100
    return labels


def preprocess(processor, record, answer=None, max_pixels=None):
    """Return model inputs and (for training) labels.

    answer=None means generation prompt (no assistant message).
    """
    img = Image.open(resolve_image(record)).convert("RGB")
    msgs = build_messages(img, record["question"], answer)
    text = processor.apply_chat_template(
        msgs,
        tokenize=False,
        add_generation_prompt=(answer is None),
    )
    inputs = processor(text=[text], images=[img], return_tensors="pt", padding=False)
    out = {k: v for k, v in inputs.items()}
    out.pop("mm_token_type_ids", None)
    if answer is not None:
        out["labels"] = make_labels(inputs["input_ids"][0], processor.tokenizer).unsqueeze(0)
    return out


def preprocess_prompt(processor, record, prompt, answer=None):
    """Like preprocess(), but with a custom user prompt (image still included)."""
    img = Image.open(resolve_image(record)).convert("RGB")
    msgs = build_messages(img, prompt, answer)
    text = processor.apply_chat_template(
        msgs, tokenize=False, add_generation_prompt=(answer is None)
    )
    inputs = processor(text=[text], images=[img], return_tensors="pt", padding=False)
    out = {k: v for k, v in inputs.items()}
    out.pop("mm_token_type_ids", None)
    if answer is not None:
        out["labels"] = make_labels(inputs["input_ids"][0], processor.tokenizer).unsqueeze(0)
    return out


def preprocess_text_only(processor, question, answer=None):
    """Text-only input (no image), used for the conflict-prior agent."""
    user = {"role": "user", "content": [{"type": "text", "text": question}]}
    msgs = [user]
    if answer is not None:
        msgs.append({"role": "assistant", "content": [{"type": "text", "text": str(answer)}]})
    text = processor.apply_chat_template(
        msgs, tokenize=False, add_generation_prompt=(answer is None)
    )
    inputs = processor(text=[text], return_tensors="pt", padding=False)
    out = {k: v for k, v in inputs.items()}
    out.pop("mm_token_type_ids", None)
    if answer is not None:
        out["labels"] = make_labels(inputs["input_ids"][0], processor.tokenizer).unsqueeze(0)
    return out


def load_processor(model_path=MODEL_ID, max_pixels=448 * 448, min_pixels=28 * 28 * 4,
                   cache_dir=None):
    from transformers import AutoProcessor
    kwargs = dict(min_pixels=min_pixels, max_pixels=max_pixels)
    if cache_dir:
        kwargs["cache_dir"] = cache_dir
    return AutoProcessor.from_pretrained(model_path, **kwargs)


def load_base_model(model_path=MODEL_ID, quantize=True, attn_implementation="sdpa",
                    cache_dir=None):
    from transformers import Qwen2_5_VLForConditionalGeneration
    kwargs = dict(
        torch_dtype=torch.bfloat16,
        device_map={"": 0},
        attn_implementation=attn_implementation,
        cache_dir=cache_dir,
        low_cpu_mem_usage=True,
    )
    if quantize:
        from transformers import BitsAndBytesConfig
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(model_path, **kwargs)
    model.config.use_cache = False
    return model


def load_lora_model(base_model, adapter_path, is_trainable=False):
    from peft import PeftModel
    return PeftModel.from_pretrained(base_model, adapter_path, is_trainable=is_trainable)


def attach_lora(base_model, r=16, alpha=32, dropout=0.05):
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    base_model = prepare_model_for_kbit_training(base_model, use_gradient_checkpointing=True)
    cfg = LoraConfig(
        r=r,
        lora_alpha=alpha,
        lora_dropout=dropout,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj",
        ],
    )
    model = get_peft_model(base_model, cfg)
    return model


def move_inputs(inputs, device="cuda"):
    out = {}
    for k, v in inputs.items():
        out[k] = v.to(device) if torch.is_tensor(v) else v
    return out


def clean_answer(text):
    for tok in ["<|im_end|>", "<|im_start|>", "<|endoftext|>"]:
        text = text.replace(tok, "")
    text = text.strip()
    # Qwen may include a newline at the end; keep the first non-empty line
    for line in text.splitlines():
        line = line.strip()
        if line:
            return line
    return text.strip()


def generate_custom(model, processor, record, prompt=None, use_image=True,
                    max_new_tokens=24):
    if prompt is None:
        inputs = preprocess(processor, record, answer=None)
    elif use_image:
        inputs = preprocess_prompt(processor, record, prompt, answer=None)
    else:
        inputs = preprocess_text_only(processor, prompt, answer=None)
    inputs = move_inputs(inputs)
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_beams=1,
            use_cache=True,
        )
    prompt_len = inputs["input_ids"].shape[1]
    return clean_answer(processor.tokenizer.decode(out[0, prompt_len:], skip_special_tokens=True))


def generate_answer(model, processor, record, max_new_tokens=24, num_beams=1,
                    max_pixels=None):
    inputs = preprocess(processor, record, answer=None)
    inputs = move_inputs(inputs)
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_beams=num_beams,
            use_cache=True,
        )
    # get the newly generated part only
    prompt_len = inputs["input_ids"].shape[1]
    gen = out[0, prompt_len:]
    return clean_answer(processor.tokenizer.decode(gen, skip_special_tokens=True))


def answer_logprob(model, processor, record, answer):
    """Sum of log-probs of answer tokens (teacher-forced)."""
    inputs = preprocess(processor, record, answer=answer)
    inputs = move_inputs(inputs)
    labels = inputs.pop("labels")
    with torch.no_grad():
        outputs = model(**inputs)
    logits = outputs.logits[:, :-1, :].float()
    labels = labels[:, 1:]
    mask = labels.ne(-100)
    logp = torch.log_softmax(logits, dim=-1).gather(-1, labels.clamp(min=0).unsqueeze(-1)).squeeze(-1)
    return float(logp[mask].sum().item())


def answer_logprob_stats(model, processor, record, answer):
    """Sum and count of answer-token log-probs (no grad)."""
    inputs = preprocess(processor, record, answer=answer)
    inputs = move_inputs(inputs)
    labels = inputs.pop("labels")
    with torch.no_grad():
        outputs = model(**inputs)
    logits = outputs.logits[:, :-1, :].float()
    labels = labels[:, 1:]
    mask = labels.ne(-100)
    logp = torch.log_softmax(logits, dim=-1).gather(-1, labels.clamp(min=0).unsqueeze(-1)).squeeze(-1)
    return float(logp[mask].sum().item()), int(mask.sum().item())


def answer_logprob_with_grad(model, processor, record, answer):
    """Answer-token sum log-prob with gradients (for DPO)."""
    inputs = preprocess(processor, record, answer=answer)
    inputs = move_inputs(inputs)
    labels = inputs.pop("labels")
    outputs = model(**inputs)
    logits = outputs.logits[:, :-1, :].float()
    labels = labels[:, 1:]
    mask = labels.ne(-100)
    logp = torch.log_softmax(logits, dim=-1).gather(-1, labels.clamp(min=0).unsqueeze(-1)).squeeze(-1)
    return logp[mask].sum()


if __name__ == "__main__":
    # quick local pipeline test (processor only; no model weights)
    p = load_processor(cache_dir=str(PROJECT_ROOT / "models" / "qwen25vl_processor"))
    d = load_json(PROC_DIR / "slake_en_train.json")[0]
    out = preprocess(p, d, answer=d["answer"])
    print("keys", list(out.keys()), "input_ids", out["input_ids"].shape, "labels", out["labels"].shape)
    print("masked", int((out["labels"] == -100).sum()), "trainable", int((out["labels"] != -100).sum()))
    print("answer", d["answer"], "decoded tail", p.tokenizer.decode(out["input_ids"][0, -8:]))
