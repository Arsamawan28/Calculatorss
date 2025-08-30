import ast
import operator as op
import streamlit as st

# ---------------------------
# Page setup
# ---------------------------
st.set_page_config(page_title="Simple Calculator", page_icon="🧮", layout="centered")
st.title("🧮 Simple Calculator")
st.caption("Basic arithmetic with a safe evaluator (no eval).")

# ---------------------------
# Safe expression evaluator
# ---------------------------
_BIN_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
}
_UNARY_OPS = {ast.UAdd: op.pos, ast.USub: op.neg}

ALLOWED_CHARS = set("0123456789+-*/().% ^\t\n ")
REPLACEMENTS = {
    "×": "*",
    "÷": "/",
    "^": "**",   # caret maps to power
    "–": "-",
    "—": "-",
    "x": "*",
    "X": "*",
    "·": "*",
}

def _sanitize(expr: str) -> str:
    expr = expr or ""
    for k, v in REPLACEMENTS.items():
        expr = expr.replace(k, v)
    return "".join(ch for ch in expr if ch in ALLOWED_CHARS)

def _eval_ast(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        # NOTE: the ']' closes the dict lookup BEFORE calling it
        return _UNARY_OPS[type(node.op)](_eval_ast(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        return _BIN_OPS[type(node.op)](left, right)
    raise ValueError("Unsupported or unsafe expression")

def safe_eval(expr: str) -> float:
    expr = _sanitize(expr)
    parsed = ast.parse(expr, mode="eval")
    return _eval_ast(parsed.body)

# ---------------------------
# Session state
# ---------------------------
if "expr" not in st.session_state:
    st.session_state.expr = ""
if "result" not in st.session_state:
    st.session_state.result = ""
if "history" not in st.session_state:
    st.session_state.history = []  # list of (expr, result)

# ---------------------------
# UI
# ---------------------------
expr_input = st.text_input(
    "Type an expression (e.g., 12.5 + 3*2)",
    value=st.session_state.expr,
    key="expr_input",
)
st.session_state.expr = expr_input

c1, c2, c3, c4, c5 = st.columns(5)

def _push(tok: str) -> None:
    st.session_state.expr += tok

with c1:
    if st.button("7"): _push("7")
    if st.button("4"): _push("4")
    if st.button("1"): _push("1")
    if st.button("0"): _push("0")

with c2:
    if st.button("8"): _push("8")
    if st.button("5"): _push("5")
    if st.button("2"): _push("2")
    if st.button("."): _push(".")

with c3:
    if st.button("9"): _push("9")
    if st.button("6"): _push("6")
    if st.button("3"): _push("3")
    if st.button("%", help="Remainder (modulus)"): _push("%")

with c4:
    if st.button("÷"): _push("÷")
    if st.button("×"): _push("×")
    if st.button("-"): _push("-")
    if st.button("+"): _push("+")

with c5:
    if st.button("C", help="Clear"):
        st.session_state.expr = ""
        st.session_state.result = ""
    if st.button("⌫", help="Backspace"):
        st.session_state.expr = st.session_state.expr[:-1]
    if st.button("("): _push("(")
    if st.button(")"): _push(")")
    if st.button("^", help="Power (maps to **)"): _push("^")

eval_col1, eval_col2 = st.columns([3, 1])
with eval_col2:
    if st.button("=", use_container_width=True):
        try:
            res = safe_eval(st.session_state.expr)
            st.session_state.result = res
            st.session_state.history.insert(0, (st.session_state.expr, res))
        except ZeroDivisionError:
            st.session_state.result = "Error: Division by zero"
        except Exception:
            st.session_state.result = "Error: Invalid expression"

st.subheader("Result")
if st.session_state.result == "":
    st.info("Enter an expression and press '=' or use the buttons.")
else:
    st.metric("Expression", st.session_state.expr if st.session_state.expr else "—")
    st.metric("Value", f"{st.session_state.result}")

if st.session_state.history:
    st.markdown("### History")
    for i, (e, r) in enumerate(st.session_state.history[:10], start=1):
        st.write(f"{i}. `{e}` = **{r}**")

st.caption("Supported: +, -, ×, ÷, %, //, ** (type ^ for power), parentheses, decimals.")
