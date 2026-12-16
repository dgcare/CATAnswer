#!/usr/bin/env python3
"""
Generate a draft answer key from a searchable PDF.

Heuristics supported:
- Lines like: "1. B", "2) C", "3：D", "4、A"
- Lines containing "答案:" / "Answer:" / "Ans:" patterns per question
- Fallback: capture text following the question number on the same line

Outputs:
- JSON and CSV with page → question_number → answer
- Optional simple PDF summary for quick viewing
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import fitz  # PyMuPDF


FULLWIDTH_LETTERS = str.maketrans(
    {
        "Ａ": "A",
        "Ｂ": "B",
        "Ｃ": "C",
        "Ｄ": "D",
        "Ｅ": "E",
        "Ｆ": "F",
        "Ｇ": "G",
        "Ｈ": "H",
    }
)


@dataclass
class AnswerItem:
    page: int
    question: str
    answer: str
    source_line: str


QUESTION_LETTER_PATTERNS: List[re.Pattern] = [
    # 1. B   |  1) B   |  1：B  | 1、B  | 1. (B)   [appearing ANYWHERE in line]
    re.compile(r"[\(（\s]?([0-9]{1,3})[\)）\.]?[\)）、：:】]?\s*[\(（\[]?([A-HＡ-Ｈa-h甲乙丙丁])\b"),
]

QUESTION_ANSWER_LABEL_PATTERNS: List[re.Pattern] = [
    # 1. 答案：香港 | 1) Answer: B | 1: Ans: C
    re.compile(r"\b([0-9]{1,3})\s*[\.)、：:】]?\s*(?:答案|解答|正確|Ans(?:wer)?)\s*[：:]\s*([^，,；;\s]+)"),
]

# Ranges like: 1-5 ABCDE
RANGE_PATTERN = re.compile(r"\b([0-9]{1,3})\s*[\-~–—至到]\s*([0-9]{1,3})\s*[：:]?\s*([A-HＡ-Ｈ甲乙丙丁\s]+)\b")


def normalize_line(line: str) -> str:
    s = line.strip()
    s = s.translate(FULLWIDTH_LETTERS)
    # Normalize parentheses
    s = s.replace("（", "(").replace("）", ")").replace("：", ":")
    return s


def extract_lines(page: fitz.Page) -> List[str]:
    # Use blocks for stable line ordering (y, x)
    blocks = page.get_text("blocks")  # [(x0, y0, x1, y1, text, block_no, block_type, ...)]
    blocks = sorted(blocks, key=lambda b: (round(b[1], 1), round(b[0], 1)))
    lines: List[str] = []
    for _, _, _, _, text, *_ in blocks:
        for raw_line in text.splitlines():
            line = normalize_line(raw_line)
            if line:
                lines.append(line)
    return lines


def parse_answers_from_lines(lines: List[str]) -> List[AnswerItem]:
    answers: List[AnswerItem] = []
    for idx, line in enumerate(lines):
        # Handle range patterns first: "1-5 ABCDE"
        m_range = RANGE_PATTERN.search(line)
        if m_range:
            start = int(m_range.group(1))
            end = int(m_range.group(2))
            seq = m_range.group(3).replace(" ", "")
            seq = seq.translate(FULLWIDTH_LETTERS)
            seq = seq.replace("甲", "A").replace("乙", "B").replace("丙", "C").replace("丁", "D")
            letters = [c.upper() for c in seq if c.upper() in "ABCDEFGH"]
            for i, q in enumerate(range(start, end + 1)):
                if i < len(letters):
                    answers.append(AnswerItem(page=-1, question=str(q), answer=letters[i], source_line=line))
            continue

        # Label patterns first
        for pat in QUESTION_ANSWER_LABEL_PATTERNS:
            m = pat.search(line)
            if m:
                qnum = m.group(1)
                ans = m.group(2).strip()
                answers.append(AnswerItem(page=-1, question=qnum, answer=ans, source_line=line))
                break
        else:
            # Letter-only patterns
            for pat in QUESTION_LETTER_PATTERNS:
                m = pat.search(line)
                if m:
                    qnum = m.group(1)
                    letter = m.group(2).upper()
                    # Map Chinese numerals to letters if needed
                    letter_map = {"甲": "A", "乙": "B", "丙": "C", "丁": "D"}
                    ans = letter_map.get(letter, letter)
                    answers.append(AnswerItem(page=-1, question=qnum, answer=ans, source_line=line))
                    break
    return answers


def build_answer_key(pdf_path: str) -> List[AnswerItem]:
    doc = fitz.open(pdf_path)
    items: List[AnswerItem] = []
    try:
        for page_index in range(len(doc)):
            page = doc.load_page(page_index)
            lines = extract_lines(page)
            page_items = parse_answers_from_lines(lines)
            for it in page_items:
                it.page = page_index + 1
            items.extend(page_items)
    finally:
        doc.close()
    return items


def write_outputs(items: List[AnswerItem], out_dir: str, base: str):
    os.makedirs(out_dir, exist_ok=True)
    # Sort by page then question number (numeric if possible)
    def qkey(q: str) -> Tuple[int, str]:
        try:
            return int(q), q
        except Exception:
            return 1_000_000, q

    items_sorted = sorted(items, key=lambda it: (it.page, qkey(it.question)))

    json_path = os.path.join(out_dir, f"{base}_answer_key.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump([asdict(it) for it in items_sorted], f, ensure_ascii=False, indent=2)

    csv_path = os.path.join(out_dir, f"{base}_answer_key.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["page", "question", "answer", "source_line"])
        for it in items_sorted:
            w.writerow([it.page, it.question, it.answer, it.source_line])

    # Simple PDF summary
    pdf_path = os.path.join(out_dir, f"{base}_answer_key.pdf")
    doc = fitz.open()
    try:
        page = doc.new_page(width=595, height=842)  # A4 portrait in points
        y = 40
        line_height = 14
        page.insert_text((40, y), f"Answer Key: {base}", fontsize=12, color=(0, 0, 0))
        y += 24
        for it in items_sorted:
            text = f"p{it.page}  Q{it.question}: {it.answer}"
            if y > 800:
                page = doc.new_page(width=595, height=842)
                y = 40
            page.insert_text((40, y), text, fontsize=11, color=(0, 0, 0))
            y += line_height
        doc.save(pdf_path)
    finally:
        doc.close()

    return {
        "json": json_path,
        "csv": csv_path,
        "pdf": pdf_path,
    }


def main():
    ap = argparse.ArgumentParser(description="Generate a draft answer key from a searchable PDF")
    ap.add_argument("--input", "-i", required=True, help="Path to input PDF")
    ap.add_argument("--output-dir", "-o", help="Output directory (default: alongside input)")
    args = ap.parse_args()

    input_pdf = args.input
    if not os.path.exists(input_pdf):
        raise FileNotFoundError(input_pdf)

    out_dir = args.output_dir or os.path.join(os.path.dirname(input_pdf), "answer_keys")
    base = Path(input_pdf).stem

    items = build_answer_key(input_pdf)
    outputs = write_outputs(items, out_dir, base)
    print("Generated:")
    for k, v in outputs.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()


