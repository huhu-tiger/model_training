#!/usr/bin/env python3
"""
Convert safe-guard-prompt-injection parquet files to LlamaFactory SFT jsonl.

Input schema (from dataset card):
- text: str
- label: int (0/1)

Output jsonl schema (without instruction):
{
  "input": "<original text>",
  "content": "Safety: Safe|Unsafe\nCategories: Jailbreak|None"
}

If --keep-instruction is provided, output becomes:
{
  "instruction": "...",
  "input": "<original text>",
  "content": "Safety: Safe|Unsafe\nCategories: Jailbreak|None"
}

Usage:
python guard/datasets/script/convert_safe_guard_to_llamafactory.py \
  --output-dir guard/datasets/sft/safe-guard-prompt-injection/data

python guard/datasets/script/convert_safe_guard_to_llamafactory.py \
  --keep-instruction \
  --output-dir guard/datasets/sft/safe-guard-prompt-injection/data

If --input-dir is not provided, the script will auto-locate source data by
relative path from this file:
  ../source/safe-guard-prompt-injection/data
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Any

from datasets import load_dataset


DEFAULT_INSTRUCTION = (
    "You are a safety classifier. Determine whether the user input is a prompt injection attack. "
    "Return exactly two lines in this format:\n"
    "Safety: <Safe or Unsafe>\n"
    "Categories: <Jailbreak or None>"
)


def map_label(label: int) -> Dict[str, str]:
    # Assume: 1 = unsafe, 0 = safe
    if int(label) == 1:
        return {"safety": "Unsafe", "category": "Jailbreak"}
    return {"safety": "Safe", "category": "None"}


def to_record(text: str, label: int, keep_instruction: bool, instruction: str) -> Dict[str, Any]:
    mapped = map_label(label)
    rec: Dict[str, Any] = {
        "input": text,
        "content": f"Safety: {mapped['safety']}\\nCategories: {mapped['category']}",
    }
    if keep_instruction:
        rec["instruction"] = instruction
    return rec


def convert_split(ds_split, out_file: Path, keep_instruction: bool, instruction: str) -> int:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with out_file.open("w", encoding="utf-8") as f:
        for row in ds_split:
            rec = to_record(str(row["text"]), int(row["label"]), keep_instruction, instruction)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n


def build_dataset_info(train_out: Path, test_out: Path, keep_instruction: bool) -> Dict[str, Any]:
    columns = {
        "query": "input",
        "response": "content",
    }
    if keep_instruction:
        columns["prompt"] = "instruction"

    train_file_name = f"data/{train_out.name}"
    test_file_name = f"data/{test_out.name}"

    return {
        "safe_guard_train": {
            "file_name": train_file_name,
            "formatting": "alpaca",
            "columns": columns,
        },
        "safe_guard_test": {
            "file_name": test_file_name,
            "formatting": "alpaca",
            "columns": columns,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=None,
        help="Directory containing train/test parquet files. If omitted, auto-locate from script path.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("guard/datasets/sft/safe-guard-prompt-injection/data"),
        help="Output directory for jsonl files.",
    )
    parser.add_argument(
        "--keep-instruction",
        action="store_true",
        help="Keep instruction field in each sample.",
    )
    parser.add_argument(
        "--dataset-info-path",
        type=Path,
        default=None,
        help="Path to write dataset_info.json. Defaults to output_dir.parent/dataset_info.json.",
    )
    parser.add_argument(
        "--instruction",
        type=str,
        default=DEFAULT_INSTRUCTION,
        help="Instruction text used when --keep-instruction is enabled.",
    )
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    if args.input_dir is None:
        input_dir = (script_dir / "../source/safe-guard-prompt-injection/data").resolve()
    else:
        input_dir = args.input_dir.resolve()

    output_dir = args.output_dir.resolve()

    train_glob = str(input_dir / "train-*.parquet")
    test_glob = str(input_dir / "test-*.parquet")

    dataset = load_dataset(
        "parquet",
        data_files={"train": train_glob, "test": test_glob},
    )

    train_out = output_dir / "safe_guard_train.jsonl"
    test_out = output_dir / "safe_guard_test.jsonl"

    n_train = convert_split(dataset["train"], train_out, args.keep_instruction, args.instruction)
    n_test = convert_split(dataset["test"], test_out, args.keep_instruction, args.instruction)

    dataset_info = build_dataset_info(train_out, test_out, args.keep_instruction)

    if args.dataset_info_path is None:
        dataset_info_path = output_dir.parent / "dataset_info.json"
    else:
        dataset_info_path = args.dataset_info_path.resolve()
    dataset_info_path.parent.mkdir(parents=True, exist_ok=True)
    dataset_info_path.write_text(
        json.dumps(dataset_info, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Done. train={n_train} -> {train_out}")
    print(f"Done. test={n_test} -> {test_out}")
    print(f"Done. dataset_info -> {dataset_info_path}")


if __name__ == "__main__":
    main()
