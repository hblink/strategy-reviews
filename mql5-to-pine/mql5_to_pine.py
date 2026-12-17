#!/usr/bin/env python3
"""mql5_to_pine.py - mechanical MQL5 to Pine v6 translator, with a receipt.

Line oriented on purpose. It maps the part of MQL5 that has a direct Pine
equivalent (inputs, globals, arithmetic, comparisons, braces as indentation,
if/for/while, bar series, a handful of indicators, market orders) and marks
everything else with a TODO line that keeps the original text. The output is a
Pine skeleton that parses, plus coverage.json, which counts what a human still
has to do and which identifiers remain unresolved.

    python3 mql5_to_pine.py a.mq5 b.mq5 --out out/
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

TYPES = {
    "double": "float", "float": "float", "int": "int", "long": "int",
    "ulong": "int", "uint": "int", "short": "int", "ushort": "int",
    "char": "int", "uchar": "int", "bool": "bool", "string": "string",
    "datetime": "int", "color": "color",
}
DEFAULTS = {"float": "na", "int": "0", "bool": "false", "string": '""', "color": "na"}

EXPR = [
    (r"\b_Symbol\b", "syminfo.ticker"),
    (r"\b_Period\b", "timeframe.period"),
    (r"\b_Point\b", "syminfo.mintick"),
    (r"\b_Digits\b", "syminfo.precision"),
    (r"\bBars\b", "bar_index + 1"),
    (r"\bTimeCurrent\s*\(\s*\)", "time"),
    (r"\bTimeLocal\s*\(\s*\)", "time"),
    (r"\bMathAbs\s*\(", "math.abs("),
    (r"\bMathMax\s*\(", "math.max("),
    (r"\bMathMin\s*\(", "math.min("),
    (r"\bMathRound\s*\(", "math.round("),
    (r"\bMathFloor\s*\(", "math.floor("),
    (r"\bMathCeil\s*\(", "math.ceil("),
    (r"\bMathPow\s*\(", "math.pow("),
    (r"\bMathSqrt\s*\(", "math.sqrt("),
    (r"\bMathLog\s*\(", "math.log("),
    (r"\bMathExp\s*\(", "math.exp("),
    (r"\bNormalizeDouble\s*\(([^,]+),\s*([^)]+)\)", r"math.round(\1, \2)"),
    (r"\bStringLen\s*\(", "str.length("),
    (r"\bStringToUpper\s*\(", "str.upper("),
    (r"\bStringToLower\s*\(", "str.lower("),
    (r"\bStringSubstr\s*\(", "str.substring("),
    (r"\bStringFind\s*\(", "str.pos("),
    (r"\bDoubleToString\s*\(", "str.tostring("),
    (r"\bIntegerToString\s*\(", "str.tostring("),
    (r"\bArraySize\s*\(", "array.size("),

    (r"\bPrint\s*\(", "log.info("),
    (r"\bAlert\s*\(", "alert("),
]

INDICATOR = {
    "iMA": {"MODE_SMA": "ta.sma", "MODE_EMA": "ta.ema", "MODE_SMMA": "ta.rma", "MODE_LWMA": "ta.wma"},
    "iRSI": {}, "iATR": {}, "iCCI": {}, "iMomentum": {}, "iStdDev": {},
}

# (pattern, short reason). Checked in order; the first hit becomes the TODO.
UNSUPPORTED = [
    (r"^\s*#include\b|^\s*#import\b|^\s*#resource\b", "include/dll/resource"),
    (r"\bstruct\s+\w+\s*\{|\bclass\s+\w+", "struct/class"),
    (r"\bnew\s+\w+", "object construction"),
    (r"\bCTrade\b|\btrade\.", "CTrade order wrapper"),
    (r"\bPositionSelect|PositionGet|PositionsTotal", "position query"),
    (r"\bOrderSend|OrderSelect|OrdersTotal|OrderGet|OrderCalc", "raw order API"),
    (r"\bHistorySelect|HistoryDeal|HistoryOrder", "deal history"),
    (r"\bSymbolInfoTick|SymbolInfoDouble|SymbolInfoInteger|SymbolInfoString", "symbol properties"),
    (r"\bAccountInfo", "account query"),
    (r"\bObjectCreate|ObjectSet|ObjectDelete|ChartRedraw|ChartGet", "chart objects"),
    (r"\bFileOpen|FileWrite|FileRead|FileClose|FileSeek", "file IO"),
    (r"\bWebRequest\b", "network call"),
    (r"\bSendNotification|SendMail", "outbound message"),
    (r"\bGlobalVariable", "terminal global variable"),
    (r"\biCustom\b|CopyBuffer|CopyRates|CopyClose|CopyTime|CopyTick", "custom indicator / history copy"),
    (r"\bOnTrade|OnTimer|OnChartEvent|OnBookEvent|EventSetTimer|EventKillTimer|ExpertRemove", "event handler"),
    (r"\bMarketBook|MqlBookInfo", "order book"),
    (r"\bSleep\s*\(", "Sleep"),
    (r"\bPrintFormat\s*\(", "printf format"),
    (r"\bMql\w+\s+\w+|\bBasket\s+\w+|\bTrade\s+\w+", "MQL5 struct type"),
]


@dataclass
class Receipt:
    file: str = ""
    code_lines: int = 0
    mapped: int = 0
    todo: int = 0
    skipped: int = 0
    inputs: int = 0
    functions: int = 0
    reasons: dict = field(default_factory=dict)
    notes: list = field(default_factory=list)

    def add_todo(self, reason: str) -> None:
        self.todo += 1
        self.reasons[reason] = self.reasons.get(reason, 0) + 1


def strip_comments(line: str) -> tuple[str, str]:
    out, comment, i, quote = [], "", 0, None
    while i < len(line):
        ch = line[i]
        if quote:
            out.append(ch)
            if ch == quote and (i == 0 or line[i - 1] != "\\"):
                quote = None
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif line.startswith("//", i):
            comment = line[i + 2:].strip()
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out).strip(), comment


PINE_RESERVED = {
    "to", "by", "var", "if", "else", "for", "while", "switch", "import", "export",
    "type", "method", "series", "simple", "const", "true", "false", "na", "and",
    "or", "not", "break", "continue",
}


RENAMED: dict[str, str] = {}


def rename(code: str) -> str:
    """MQL5 allows identifiers that Pine reserves ('to', 'var'); suffix them.

    Only *declared* names reach this function, so a keyword such as `not` or
    `false` that the translator itself emits is never renamed by accident; the
    mapping is remembered and replayed inside expressions by rewrite_expr.
    """
    for word in PINE_RESERVED:
        if re.search(rf"\b{word}\b", code):
            RENAMED[word] = f"{word}_"
            code = re.sub(rf"\b{word}\b", f"{word}_", code)
    return code


def rewrite_expr(code: str) -> str:
    code = re.sub(r"\((int|double|float|long|ulong|uint|bool|string)\)\s*([\w\.]+|\w+\([^()]*\))", r"\1(\2)", code)
    # MQL5 enum casts have no Pine meaning: drop them
    code = re.sub(r"\([A-Z][A-Z0-9_]*\)\s*", "", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)\s*\+=\s*(.+)$", r"\1 := \1 + \2", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)\s*-=\s*(.+)$", r"\1 := \1 - \2", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)\s*\*=\s*(.+)$", r"\1 := \1 * \2", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)\s*/=\s*(.+)$", r"\1 := \1 / \2", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)\+\+$", r"\1 := \1 + 1", code)
    code = re.sub(r"^(\w[\w\.\[\]]*)--$", r"\1 := \1 - 1", code)
    for pat, rep in EXPR:
        code = re.sub(pat, rep, code)
    code = code.replace("&&", " and ").replace("||", " or ")
    code = re.sub(r"(?<![=!<>])!(?!=)", " not ", code)
    code = re.sub(r"\bNULL\b|\bEMPTY_VALUE\b", "na", code)
    for _old, _new in RENAMED.items():
        code = re.sub(rf"\b{_old}\b", _new, code)
    return code


def split_call(text: str) -> tuple[str, str, str] | None:
    """Split 'kw (cond) rest' on the balanced paren, not on the first ')'.

    Lazy regular expressions get this wrong: in 'if(MathAbs(a - b) > 60.0)' the
    first ')' closes MathAbs, not the condition.
    """
    m = re.match(r"^(if|while|for|else\s+if)\s*\(", text)
    if not m:
        return None
    start = text.index("(", m.start())
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return m.group(1), text[start + 1:i], text[i + 1:].strip()
    return None


def dangling(text: str) -> bool:
    """True when a statement ends in an operator, i.e. it continues on the next line."""
    return bool(re.search(r"(\band|\bor|&&|\|\||[+\-*/=<>,])$", text.strip()))


def expand_inline_braces(lines: list[str]) -> list[str]:
    """Turn `if (x) { a; b; }` into one statement per line before the main loop."""
    out: list[str] = []
    for line in lines:
        s = line.rstrip()
        body = s.strip()
        if "{" in body and "}" in body:
            m = re.match(r"^(.*?)\{(.*)\}\s*$", body)
            if m and "{" not in m.group(2) and "}" not in m.group(2):
                head, inner = m.group(1).strip(), m.group(2).strip()
                if head:
                    out.append(head + " {")
                for part in [x.strip() for x in inner.split(";") if x.strip()]:
                    out.append(part + ";")
                out.append("}")
                continue
        out.append(line)
    return out


def logical_lines(text: str):
    """Join MQL5 lines whose call or condition continues across lines."""
    buf = ""
    for raw_line in text.splitlines():
        cand = (buf + " " + raw_line.strip()) if buf else raw_line
        probe, _ = strip_comments(cand)
        if probe.count("(") - probe.count(")") <= 0:
            yield cand
            buf = ""
        else:
            buf = cand
    if buf:
        yield buf


def translate(source: str, stem: str) -> tuple[str, Receipt]:
    rec = Receipt(file=stem)
    out: list[str] = []
    level = 0          # current indentation depth
    in_struct = 0
    struct_depth = 0
    fn_level = 0       # indentation of the current user function body
    skip_open = False  # the next '{' closes a block the header already opened
    defined: set = set()   # names already declared in the emitted Pine
    suppress = 0           # >0 while a TODO'd block is being commented out
    suppress_next = False  # the next '{' starts a block that belongs to a TODO
    pending_block = False  # a braceless if/for/while header awaits its statement

    def emit(text: str, extra: int = 0) -> None:
        nonlocal pending_block
        if pending_block and text.startswith("//"):
            out.append("    " * (level + extra) + text)
            return
        if pending_block:
            pending_block = False
            out.append("    " * (level + 1) + text)
            return
        out.append("    " * (level + extra) + text)

    def todo(reason: str, original: str) -> None:
        nonlocal suppress_next, pending_block
        rec.add_todo(reason)
        pending_block = False
        emit(f"// TODO(mql5): {reason}")
        emit("//   " + original)
        if original.rstrip().endswith("{") or re.match(r"^(for|if|while|switch|else)\b", original.strip()):
            suppress_next = True

    for raw in expand_inline_braces(list(logical_lines(source))):
        code, comment = strip_comments(raw)
        stripped_peek = code.strip()
        if not code:
            if comment:
                emit("// " + comment)
            continue
        rec.code_lines += 1

        if suppress_next and stripped_peek != "{":
            suppress_next = False
        if suppress:
            suppress += code.count("{") - code.count("}")
            emit("//   " + code)
            if suppress <= 0:
                suppress = 0
            continue

        # --- preprocessor
        if code.startswith("#property"):
            continue
        if code.startswith(("#include", "#import", "#resource")):
            todo("include/dll/resource", code)
            continue

        # --- struct / class bodies: keep as a comment block
        if re.match(r"^\s*(struct|class)\s+\w+", code):
            in_struct, struct_depth = 1, 0
            rec.add_todo("struct/class")
            emit(f"// TODO(mql5): {code} - replace with a Pine user-defined type")
            continue
        if in_struct:
            struct_depth += code.count("{") - code.count("}")
            emit("//   " + code)
            if struct_depth <= 0 and "}" in code:
                in_struct = 0
            continue

        # --- brace bookkeeping (MQL5 blocks become Pine indentation)
        stripped = code.strip()
        if re.match(r"^\{.*\}$", stripped):
            # `{ Halt(); return x; }` is a block written on one line: open it only
            # if the preceding braceless header has not already opened one.
            inner = stripped.strip("{}").strip()
            opened = False
            if pending_block:
                pending_block = False
                level += 1
                opened = True
            for part in [p.strip() for p in inner.split(";") if p.strip()]:
                if part.startswith("return"):
                    body = part[6:].strip()
                    emit("_result := " + rewrite_expr(body) if body else "// return void")
                else:
                    emit(rewrite_expr(part))
            if opened:
                level -= 1
            rec.mapped += 1
            continue
        if stripped in ("{",):
            if suppress_next:
                suppress_next = False
                suppress = 1
                emit("//   {")
                continue
            pending_block = False
            if skip_open:
                skip_open = False
            else:
                level += 1
            continue
        if stripped in ("}", "};"):
            level = max(0, level - 1)
            if fn_level and level < fn_level:
                fn_level = 0
            continue
        if re.match(r"^\}\s*else", stripped):
            level = max(0, level - 1)
            emit("else")
            level += 1
            skip_open = True
            continue
        trailing_open = stripped.endswith("{")
        if trailing_open:
            stripped = stripped[:-1].strip()

        # --- inputs
        m = re.match(r'input\s+group\s+"([^"]*)"', stripped)
        if m:
            emit(f"// ---- {m.group(1)} ----")
            continue
        m = re.match(r"input\s+(\w+)\s+(\w+)\s*=\s*(.+?);$", stripped)
        if m:
            mtype, name, default = m.group(1), m.group(2), m.group(3)
            ptype = TYPES.get(mtype, "float")
            title = comment or name
            kind = {"float": "float", "int": "int", "bool": "bool", "string": "string", "color": "color"}[ptype]
            emit(f'{name} = input.{kind}({default}, "{title}")')
            defined.add(name)
            rec.inputs += 1
            rec.mapped += 1
            continue
        if re.match(r"^\s*enum\s+\w+", stripped):
            rec.add_todo("enum")
            emit(f"// TODO(mql5): {stripped} - Pine has no enum; use string constants")
            continue

        # --- event handlers
        m = re.match(r"^(?:void|int|double|bool|string|datetime|long)\s+(On\w+)\s*\(([^)]*)\)$", stripped)
        if m:
            name = m.group(1)
            rec.functions += 1
            if name in ("OnTick", "OnCalculate"):
                emit("// ---- OnTick: once per closed bar ----")
                emit("if barstate.isconfirmed")
                level += 1
                skip_open = True
                continue
            rec.skipped += 1
            emit(f"// ---- {name}: no Pine hook; body folded into the script or dropped ----")
            level += 1
            skip_open = True
            continue

        # --- user function
        m = re.match(r"^(\w+)\s+(\w+)\s*\(([^)]*)\)$", stripped)
        if m and m.group(1) not in ("if", "for", "while", "switch", "return"):
            rtype, fname, args = m.group(1), m.group(2), m.group(3)
            pargs = ", ".join(rename(re.sub(r"[^\w]", "", a.split()[-1])) for a in args.split(",") if a.strip())
            for a in pargs.split(","):
                if a.strip():
                    defined.add(a.strip())
            rec.functions += 1
            emit(f"{fname}({pargs}) =>")
            level += 1
            skip_open = True
            fn_level = level
            pine_type = TYPES.get(rtype, "float")
            emit(f"{pine_type} _result = {DEFAULTS.get(pine_type, 'na')}")
            rec.notes.append(f"function {fname}({pargs})")
            continue

        # --- return
        m = re.match(r"^return\s*(.*?);?$", stripped)
        if m:
            if dangling(m.group(1)):
                todo("statement continues on the next line", stripped)
                continue
            if m.group(1):
                emit("_result := " + rewrite_expr(m.group(1)))
            else:
                emit("// return void")
            rec.mapped += 1
            continue

        # --- if / else / for / while
        sp = split_call(stripped)
        m = None
        if sp and sp[0] == "if" and sp[2]:
            emit("if " + rewrite_expr(sp[1]))
            level += 1
            inner = sp[2].rstrip(";")
            if dangling(inner):
                todo("statement continues on the next line", stripped)
                level -= 1
                continue
            if inner.startswith("return"):
                emit("_result := " + rewrite_expr(inner[6:].strip()))
            elif inner == "continue":
                emit("// continue: restructure the loop for Pine")
            elif inner == "break":
                emit("break")
            else:
                emit(rewrite_expr(inner))
            level -= 1
            rec.mapped += 1
            continue
        if sp and sp[0] == "if" and not sp[2]:
            emit("if " + rewrite_expr(sp[1]))
            pending_block = True
            rec.mapped += 1
            continue
        if sp and sp[0].startswith("else") and not sp[2]:
            emit("else if " + rewrite_expr(sp[1]))
            rec.mapped += 1
            continue
        if stripped == "else":
            emit("else")
            rec.mapped += 1
            continue
        m = re.match(r"^for\s*\(\s*(?:int\s+)?(\w+)\s*=\s*([^;]+);\s*\1\s*<\s*([^;]+);\s*\1(?:\+\+|\s*\+=\s*1)\s*\)$", stripped)
        if m:
            emit(f"for {m.group(1)} = {rewrite_expr(m.group(2))} to ({rewrite_expr(m.group(3))}) - 1")
            defined.add(m.group(1))
            rec.mapped += 1
            continue
        if sp and sp[0] == "while" and not sp[2]:
            emit("while " + rewrite_expr(sp[1]))
            pending_block = True
            rec.mapped += 1
            continue
        if re.match(r"^(switch|case|default)\b", stripped):
            rec.add_todo("switch")
            emit(f"// TODO(mql5): {stripped} - Pine uses switch with a different shape")
            continue

        # --- bitwise / shift
        if re.search(r"(?<![<>=!])[\^]|<<|>>|(?<![&])&(?![&])|(?<![|])\|(?![|])", stripped):
            todo("bitwise operator", stripped)
            continue

        # --- unsupported API surface
        reason = None
        for pat, why in UNSUPPORTED:
            if re.search(pat, stripped):
                reason = why
                break
        if reason:
            todo(reason, stripped)
            continue

        # --- indicator handle -> ta.* series
        m = re.search(r"\b(iMA|iRSI|iATR|iCCI|iMomentum|iStdDev)\s*\(([^;]*)\)", stripped)
        if m:
            name, args = m.group(1), [a.strip() for a in m.group(2).split(",")]
            fn = "ta.sma"
            for token, repl in INDICATOR.get(name, {}).items():
                if token in args:
                    fn = repl
            if name != "iMA":
                fn = {"iRSI": "ta.rsi", "iATR": "ta.atr", "iCCI": "ta.cci",
                      "iMomentum": "ta.mom", "iStdDev": "ta.stdev"}[name]
            params = [a for a in args if re.fullmatch(r"\d+(\.\d+)?", a)]
            period = params[0] if params else "14"
            call = f"{fn}({period})" if name == "iATR" else f"{fn}(close, {period})"
            target = re.match(r"^(\w+)\s*=", stripped)
            if target:
                emit(f"{target.group(1)} = {call}")
            else:
                emit(call)
            rec.mapped += 1
            rec.notes.append(f"{name} -> {call}")
            continue

        # --- several statements on one line
        if stripped.count(";") > 1 and stripped.count('"') % 2 == 0:
            for part in [p.strip() for p in stripped.split(";") if p.strip()]:
                emit(rewrite_expr(part))
            rec.mapped += 1
            continue

        # --- global / local declaration
        m = re.match(r"^(double|float|int|long|ulong|uint|bool|string|datetime|color)\s+(.+?);?$", stripped)
        if m:
            ptype = TYPES.get(m.group(1), "float")
            decls, depth, cur = [], 0, ""
            for ch in m.group(2):
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                if ch == "," and depth == 0:
                    decls.append(cur)
                    cur = ""
                else:
                    cur += ch
            decls.append(cur)
            for d in decls:
                d = d.strip().rstrip(";")
                if "=" in d:
                    nm, val = [x.strip() for x in d.split("=", 1)]
                    nm = rename(nm)
                    emit(f"{'var ' if level == 0 else ''}{ptype} {nm} = {rewrite_expr(val)}")
                    defined.add(nm)
                else:
                    d = rename(d)
                    emit(f"{'var ' if level == 0 else ''}{ptype} {d} = {DEFAULTS.get(ptype, 'na')}")
                    defined.add(d)
            rec.mapped += 1
            continue

        # --- plain statement
        stmt = stripped.rstrip(";")
        if dangling(stmt):
            todo("statement continues on the next line", stripped)
            continue
        m = re.match(r"^(\w+)\s*=\s*(.+)$", stmt)
        if m and m.group(1) not in defined:
            emit(f"{m.group(1)} = {rewrite_expr(m.group(2))}")
            defined.add(m.group(1))
            rec.mapped += 1
            continue
        if re.match(r"^\w[\w\.\[\]]*\s*(=|\+=|-=|\*=|/=)", stmt) or re.match(r"^\w[\w\.]*\s*\(", stmt):
            emit(rewrite_expr(stmt))
            rec.mapped += 1
            continue

        todo("unclassified", stripped)

    header = [
        "//@version=6",
        f"// Mechanically translated from {stem}.mq5 by mql5_to_pine.py.",
        "// TODO lines are work a human still has to do; the receipt is coverage.json.",
        "",
        f'strategy("mql5_to_pine: {stem}", overlay = true, initial_capital = 10000)',
        "",
    ]
    return "\n".join(header + out) + "\n", rec


PINE_NS = {
    "close", "open", "high", "low", "volume", "time", "bar_index", "na", "true", "false",
    "math", "ta", "str", "input", "syminfo", "strategy", "color", "label", "line", "box",
    "table", "plot", "plotshape", "plotchar", "hline", "fill", "bgcolor", "barcolor",
    "alert", "log", "array", "matrix", "map", "request", "timeframe", "barstate", "session",
    "dayofweek", "year", "month", "dayofmonth", "hour", "minute", "second", "float", "int",
    "bool", "string", "var", "if", "else", "for", "to", "by", "while", "and", "or", "not",
    "switch", "break", "continue", "series", "simple", "const", "type", "method", "export",
    "import", "max_bars_back", "overlay", "initial_capital", "currency", "commission_type",
    "commission_value", "slippage", "default_qty_type", "default_qty_value", "pyramiding",
    "calc_on_every_tick", "process_orders_on_close", "fill_orders_on_standard_ohlc",
}


def audit(pine: str) -> dict:
    """Count emitted lines that still reference an identifier Pine cannot resolve."""
    defined = set()
    for line in pine.splitlines():
        st = line.strip()
        m = re.match(r"^(?:var\s+)?(?:float|int|bool|string|color)\s+(\w+)\s*=", st)
        if m:
            defined.add(m.group(1))
        m = re.match(r"^(\w+)\s*=\s*input\.", st)
        if m:
            defined.add(m.group(1))
        m = re.match(r"^(\w+)\s*\(([^)]*)\)\s*=>", st)
        if m:
            defined.add(m.group(1))
            for a in m.group(2).split(","):
                if a.strip():
                    defined.add(a.strip().split()[-1])
    clean = tainted = todo = 0
    unknown: dict = {}
    for line in pine.splitlines():
        st = line.strip()
        if not st or st.startswith("//"):
            if st.startswith("// TODO"):
                todo += 1
            continue
        ids = re.findall(r"(?<![.\w])([A-Za-z_]\w*)", re.sub(r'"[^"]*"', "", st))
        bad = [i for i in ids if i not in defined and i not in PINE_NS]
        if bad:
            tainted += 1
            for b in bad:
                unknown[b] = unknown.get(b, 0) + 1
        else:
            clean += 1
    return {"clean_lines": clean, "tainted_lines": tainted, "todo_lines": todo,
            "unknown_identifiers": dict(sorted(unknown.items(), key=lambda kv: -kv[1])[:25])}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out", default="out")
    args = ap.parse_args()

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    receipts = []
    for src in args.sources:
        p = Path(src)
        text, rec = translate(p.read_text(errors="replace"), p.stem)
        (outdir / f"{p.stem}.pine").write_text(text)
        aud = audit(text)
        receipts.append({
            "file": p.name, "stem": p.stem, "code_lines": rec.code_lines,
            "mapped": rec.mapped, "todo": rec.todo, "skipped": rec.skipped,
            "inputs": rec.inputs, "functions": rec.functions,
            "mapped_pct": round(100 * rec.mapped / max(1, rec.mapped + rec.todo), 1),
            "audit": aud,
            "clean_pct": round(100 * aud["clean_lines"] / max(1, aud["clean_lines"] + aud["tainted_lines"]), 1),
            "todo_reasons": dict(sorted(rec.reasons.items(), key=lambda kv: -kv[1])),
            "notes": rec.notes[:20],
        })
    (outdir / "coverage.json").write_text(json.dumps(receipts, indent=2))
    for r in receipts:
        print(f"{r['file']:32s} code={r['code_lines']:4d} mapped={r['mapped']:4d} "
              f"todo={r['todo']:4d} {r['mapped_pct']:5.1f}%  inputs={r['inputs']}")
        print("   ", r["todo_reasons"])
        print(f"    clean={r['audit']['clean_lines']} tainted={r['audit']['tainted_lines']} "
              f"todo={r['audit']['todo_lines']} clean%={r['clean_pct']}")


if __name__ == "__main__":
    main()
