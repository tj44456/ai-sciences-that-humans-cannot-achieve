"""F010: a local display and graphics settings check.

This tool compares a fixture of intended settings with a fixture of current
settings. It can report HDR mode, DirectX version, and texture filtering.
It does not change a display, does not change tysbox, and does not claim
that HDR looks like real light. Changing what other people's content looks
like everywhere is not possible. Mock output does not mark the wish done.
"""
from __future__ import annotations

WISH_ID = "F010"
WISH_TEXT = (
    "Make everything on the screens look as its creators intended "
    "(textures, DirectX 9/12), including HDR that looks like real light."
)
ITU_SOURCE = (
    "Recommendation ITU-R BT.2100-3 (02/2025), Image parameter values for "
    "high dynamic range television, https://www.itu.int/rec/R-REC-BT.2100-3-202502-I/en"
)
D3D12_SOURCE = (
    "Microsoft, Direct3D 12 programming guide, "
    "https://learn.microsoft.com/en-us/windows/win32/direct3d12/directx-12-programming-guide"
)
HDR_MODES = ("SDR", "PQ", "HLG")
DIRECTX_VERSIONS = ("9", "12")
TEXTURE_FILTERS = ("point", "linear", "anisotropic")
CHECKED_KEYS = ("hdr_mode", "directx", "texture_filter")


class DisplayCheckError(ValueError):
    """The display or graphics settings check cannot be completed."""


def _settings(values, name: str) -> dict:
    if not isinstance(values, dict):
        raise DisplayCheckError(f"{name} must be a settings map")
    missing = [key for key in CHECKED_KEYS if key not in values]
    if missing:
        raise DisplayCheckError(f"{name} is missing {', '.join(missing)}")
    hdr = str(values["hdr_mode"]).strip().upper()
    directx = str(values["directx"]).strip()
    texture = str(values["texture_filter"]).strip().lower()
    if hdr not in HDR_MODES:
        raise DisplayCheckError("hdr_mode must be SDR, PQ, or HLG")
    if directx not in DIRECTX_VERSIONS:
        raise DisplayCheckError("directx must be 9 or 12")
    if texture not in TEXTURE_FILTERS:
        raise DisplayCheckError("texture_filter must be point, linear, or anisotropic")
    return {
        "hdr_mode": hdr,
        "directx": directx,
        "texture_filter": texture,
    }


def check_settings(intended, actual) -> dict:
    """Compare intended and current fixture settings. This changes nothing."""
    wanted = _settings(intended, "intended")
    current = _settings(actual, "actual")
    mismatches = []
    for key in CHECKED_KEYS:
        if wanted[key] != current[key]:
            mismatches.append(
                {
                    "setting": key,
                    "intended": wanted[key],
                    "actual": current[key],
                }
            )
    matched = not mismatches
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "settings_check",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "matched": matched,
        "intended": wanted,
        "actual": current,
        "mismatches": mismatches,
        "changes_display": False,
        "changes_others_content": False,
        "hdr_looks_like_real_light": False,
        "guide": (
            "Keep the HDR mode on PQ or HLG when the content is HDR, as "
            "ITU-R BT.2100-3 specifies those two HDR-TV methods. Keep "
            "DirectX 9 or DirectX 12 as the content requires. Direct3D 12 "
            "is the later graphics API. Keep the texture filter the "
            "content intended."
        ),
        "limits": (
            "This check reads fixture settings only. It does not change a "
            "display, does not change tysbox, and cannot make every screen "
            "or other people's content look as its creators intended. It "
            "does not claim that HDR looks like real light."
        ),
        "sources": [ITU_SOURCE, D3D12_SOURCE],
        "note": (
            "F010 checks local display and graphics settings against the "
            "intended fixture. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def refuse_apply() -> dict:
    """Refuse changing display settings."""
    raise DisplayCheckError(
        "changing display settings waits for Ty; this check changes nothing"
    )


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F010 tool never does either."""
    return False
