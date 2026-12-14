"""
V25 Sandboxed On-The-Fly AI-Coded 2D Motion Graphics Engine (`factory/render/ai_motion.py`).
Allows the AI Motion Designer to write a completely UNIQUE 2D animation function for ANY moment
in ANY script (e.g., spinning cricket pitch & ball arc, animated 24/7 clock, deep-sea sonar wave,
boiling volcano, video-editing timeline scrub, rocket launch trajectory, money flow, lock breaking) —
ZERO hardcoded templates, ZERO crashes!

Security & Reliability:
  1) Strict AST validator forbids all imports, file/os/sys access, dunder attribute access, exec/eval.
  2) Provides safe math, easing (`ease_out`, `ease_in_out`, `lerp`, `clamp`), RGB color helpers,
     and mixed-script `draw_text(x, y, text, size, color, align='center', max_w=860)`.
  3) Dry-runs `p=0.0, 0.5, 1.0` on a throwaway canvas in ~0.03s BEFORE rendering!
"""
import ast
import logging
import math
from PIL import Image, ImageDraw
from factory.render.text_engine import draw_centered_mixed_block, draw_mixed, measure_mixed

log = logging.getLogger("vf.render.ai_motion")

FORBIDDEN_NODES = (
    ast.Import,
    ast.ImportFrom,
    ast.Global,
    ast.Nonlocal,
    ast.With,
    ast.AsyncWith,
    ast.Raise,
    ast.Try,
    ast.Delete,
)

FORBIDDEN_NAMES = {
    "__import__", "eval", "exec", "compile", "open", "input", "globals", "locals",
    "vars", "dir", "getattr", "setattr", "delattr", "type", "object", "super",
    "os", "sys", "subprocess", "pathlib", "shutil", "socket", "httpx",
}


def _ease_out(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 1.0 - (1.0 - x) ** 3


def _ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 3 * x * x - 2 * x * x * x


def _lerp(a: float, b: float, t: float) -> float:
    return float(a) + (float(b) - float(a)) * float(t)


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(float(lo), min(float(hi), float(v)))


def _rgba(rgb, alpha: int = 255) -> tuple[int, int, int, int]:
    if isinstance(rgb, (tuple, list)) and len(rgb) >= 3:
        return (int(rgb[0]), int(rgb[1]), int(rgb[2]), max(0, min(255, int(alpha))))
    return (212, 255, 0, max(0, min(255, int(alpha))))


def _validate_ast(code: str) -> ast.Module:
    tree = ast.parse(code, mode="exec")
    for node in ast.walk(tree):
        if isinstance(node, FORBIDDEN_NODES):
            raise ValueError(f"Disallowed AST node: {type(node).__name__}")
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            raise ValueError(f"Disallowed identifier: {node.id}")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise ValueError(f"Disallowed dunder attribute: {node.attr}")
    return tree


def compile_ai_motion(code: str, theme: dict, fonts: dict[str, str]):
    """
    Compiles & dry-runs an AI-written `draw_scene(draw, W, H, p, t, theme, draw_text)` function.
    Returns callable `fn(draw, W, H, p, t, theme, draw_text)` if 100% valid, else `None`.
    """
    src = (code or "").strip()
    if not src or "def draw_scene" not in src or len(src) > 7500:
        return None
    # Strip markdown code fences if present
    if src.startswith("```"):
        lines = src.splitlines()
        src = "\n".join(l for l in lines if not l.strip().startswith("```")).strip()

    try:
        tree = _validate_ast(src)
    except Exception as e:
        log.debug("AI motion AST rejected: %s", str(e)[:120])
        return None

    safe_builtins = {
        "range": range, "len": len, "int": int, "float": float, "str": str, "bool": bool,
        "abs": abs, "min": min, "max": max, "round": round, "sum": sum, "enumerate": enumerate,
        "zip": zip, "list": list, "tuple": tuple, "dict": dict, "sorted": sorted, "reversed": reversed,
    }
    ns = {
        "__builtins__": safe_builtins,
        "math": math,
        "sin": math.sin, "cos": math.cos, "pi": math.pi, "radians": math.radians, "sqrt": math.sqrt,
        "ease_out": _ease_out, "ease_in_out": _ease_in_out, "lerp": _lerp, "clamp": _clamp, "rgba": _rgba,
    }
    try:
        exec(compile(tree, "<ai_motion>", "exec"), ns, ns)
    except Exception as e:
        log.debug("AI motion compile failed: %s", str(e)[:120])
        return None

    fn = ns.get("draw_scene")
    if not callable(fn):
        return None

    # 3-frame dry-run test on a 1080x1920 throwaway RGBA canvas!
    try:
        test_ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        test_dr = ImageDraw.Draw(test_ov)

        def _make_text_helper(dr):
            def _dt(x, y, text, size=42, color=None, align="center", max_w=860, stroke=0):
                col = color if color is not None else theme["inkDark"]
                txt = str(text or "")
                if not txt:
                    return
                if align == "center":
                    draw_centered_mixed_block(
                        dr, txt, int(y), int(max_w), fonts, int(size), col,
                        stroke_fill=(0, 0, 0) if stroke else None, stroke_width=int(stroke),
                        cx=int(x), max_lines=3,
                    )
                else:
                    draw_mixed(dr, int(x), int(y), txt, fonts, int(size), col, stroke_width=int(stroke), stroke_fill=(0, 0, 0) if stroke else None)
            return _dt

        dt_helper = _make_text_helper(test_dr)
        for p_val, t_val in ((0.0, 0.0), (0.5, 1.5), (1.0, 3.0)):
            fn(test_dr, 1080, 1920, p_val, t_val, theme, dt_helper)

        # Ensure it actually drew visible pixels (not an empty blank canvas!)
        bbox = test_ov.getbbox()
        if not bbox or (bbox[2] - bbox[0]) < 80 or (bbox[3] - bbox[1]) < 80:
            log.debug("AI motion dry-run drew empty/tiny canvas — rejecting!")
            return None
        return fn
    except Exception as e:
        log.debug("AI motion dry-run runtime error: %s", str(e)[:140])
        return None
