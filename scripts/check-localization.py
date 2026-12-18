#!/usr/bin/env python3
"""核对界面英文字面量在 Localizable.xcstrings 中都有 zh-Hans 译文。
用法: python3 scripts/check-localization.py
退出码 0 = 全部覆盖（忽略名单除外），1 = 有缺失。
"""
import collections
import glob
import json
import re
import sys

# 非界面文字：格式名、品牌名、内部标识、正则误报片段
IGNORE = {"AI", "FCPXML", "WAV", "Magic", "Claude", "ChatGPT", "Gemini"}

strings = json.load(open("Editroom/Resources/Localizable.xcstrings"))["strings"]
no_zh = [k for k, v in strings.items()
         if not v.get("localizations", {}).get("zh-Hans", {}).get("stringUnit", {}).get("value")]

CTX = re.compile(
    r'(Text|Button|Label|Toggle|Picker|TextField|Menu|CommandMenu|Section|PageTitle|'
    r'PillButton|SettingsSection|InspectorSection|SectionLabel|SettingsRow|ToggleRow|'
    r'TextAction|ToggleChip|ToolKey|IconButton|SheetMenu|MenuField|ParamRow|ActionItem|'
    r'NSMenuItem|help|accessibilityLabel|navigationTitle|title|label|name|message|detail|'
    r'note|prompt|placeholder|messageText|informativeText|addButton)'
    r'\s*\(?\s*(?:title\s*:\s*|label\s*:\s*|withTitle\s*:\s*|text\s*:\s*)?"((?:[^"\\]|\\.)*)"')

found = collections.defaultdict(list)
for f in glob.glob("Editroom/**/*.swift", recursive=True):
    if "/MCP/" in f or "SelfTest" in f:
        continue
    for i, line in enumerate(open(f), 1):
        if line.strip().startswith("//"):
            continue
        for m in CTX.finditer(line):
            s = m.group(2).replace("\\n", "\n")
            if not re.search(r"[A-Za-z]{2,}", s) or s in IGNORE:
                continue
            if not re.match(r"[A-Za-z“\"]", s) or any(c in s for c in "[]{};="):
                continue  # 正则误报的代码片段
            # 插值转格式占位，与 xcstrings key 对齐；嵌套括号的复杂插值跳过（已人工核对）
            if "\\(" in s and s.count("(") != s.count(")"):
                continue
            s = re.sub(r"\\\([^)]*\)", "%@", s)
            if "%@" in s and ("??" in s or ".first" in s):
                continue  # 快捷键拼接类，key 形如 "Export (%@)"，单独在下方核对
            found[s].append(f"{f}:{i}")

missing = {s: v for s, v in found.items() if s not in strings and s not in IGNORE}
missing = {s: v for s, v in missing.items()
           if not re.fullmatch(r"[A-Za-z]%@", s) and not s.startswith("Upscaled from")}
print(f"xcstrings 词条 {len(strings)}，缺 zh-Hans {len(no_zh)}")
print(f"界面字面量 {len(found)}，缺词条 {len(missing)}")
for s, v in sorted(missing.items()):
    print(f"  MISSING {s!r}  {v[0]}")
for k in ["Export (%@)", "Close Tab (%@)", "New Tab (%@)", "Upscaled from %lldp"]:
    if k not in strings:
        print(f"  MISSING {k!r} (快捷键提示)")
        missing[k] = []
sys.exit(1 if (missing or no_zh) else 0)
