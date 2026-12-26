"""F034: a cited explainer of how code is executed.

This note records published descriptions of stored-program computers,
the Python execution model, CPython bytecode, and deep-learning
inference. A local fixture runs a small add function written in this
module and lists that function's CPython bytecode. It does not
decompile third-party software, does not reverse engineer software,
and does not bypass security. Claims stay on the evidence ladder and
are never marked proven. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

import dis

WISH_ID = "F034"
WISH_TEXT = (
    "Study how code is executed and the mechanisms that make "
    "computers and AI work."
)
EDVAC_SOURCE = (
    "Computer History Museum, First Draft of a Report on the EDVAC, "
    "30 June 1945, https://www.computerhistory.org/tdih/june/30/"
)
PYTHON_EXEC_SOURCE = (
    "Python Software Foundation, Execution model, Python Language "
    "Reference, https://docs.python.org/3/reference/executionmodel.html"
)
PYTHON_DIS_SOURCE = (
    "Python Software Foundation, dis -- Disassembler for Python "
    "bytecode, Python Standard Library, "
    "https://docs.python.org/3/library/dis.html"
)
DEEP_LEARNING_SOURCE = (
    "LeCun, Bengio, and Hinton, Deep learning, Nature 521(7553):"
    "436-444, 28 May 2015, https://doi.org/10.1038/nature14539"
)

# Local fixture written in this module. Not third-party software.
FIXTURE_LEFT = 1
FIXTURE_RIGHT = 2
FIXTURE_SUM = 3


def add(left: int, right: int) -> int:
    """Return the sum of two integers. This is the local F034 fixture."""
    return left + right


def fixture_run() -> dict:
    """Run the local add fixture and list its CPython bytecode names."""
    result = add(FIXTURE_LEFT, FIXTURE_RIGHT)
    opnames = [instruction.opname for instruction in dis.get_instructions(add)]
    return {
        "left": FIXTURE_LEFT,
        "right": FIXTURE_RIGHT,
        "result": result,
        "expected": FIXTURE_SUM,
        "matches": result == FIXTURE_SUM,
        "opnames": opnames,
        "own_fixture_only": True,
        "decompiles_third_party": False,
        "software_reverse_engineering": False,
        "bypasses_security": False,
    }


def research_note() -> dict:
    """Return a cited F034 explainer. The wish stays unfinished."""
    fixture = fixture_run()
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "decompiles_third_party": False,
        "software_reverse_engineering": False,
        "bypasses_security": False,
        "fixture": fixture,
        "established": (
            "The Computer History Museum records that the 1945 EDVAC "
            "draft described a stored-program computer in which "
            "instructions as well as data could be held in one large "
            "internal memory. The Python Language Reference says a "
            "Python program is constructed from code blocks, and that "
            "a code block is executed in an execution frame. The "
            "Python Standard Library documents the dis module as a "
            "disassembler for CPython bytecode, and notes that "
            "bytecode is an implementation detail of the CPython "
            "interpreter. LeCun, Bengio, and Hinton describe deep "
            "learning as computational models composed of multiple "
            "processing layers that learn representations of data, "
            "using the backpropagation algorithm to change internal "
            "parameters."
        ),
        "open_question": (
            "Whether this cited explainer already finishes Ty's study "
            "of how every computer and AI system executes stays an "
            "open question. This note records published descriptions "
            "and one local fixture. It does not claim that the wish "
            "is done."
        ),
        "speculation": (
            "A claim that listing one fixture's bytecode explains "
            "every computer and AI system, or that this note makes "
            "the catalog wish done, is speculative and is not treated "
            "as established."
        ),
        "limits": (
            "This note is a cited explainer. It inspects bytecode "
            "only for a local fixture written in this module. It "
            "does not decompile third-party software, does not "
            "reverse engineer software, and does not bypass security."
        ),
        "sources": [
            EDVAC_SOURCE,
            PYTHON_EXEC_SOURCE,
            PYTHON_DIS_SOURCE,
            DEEP_LEARNING_SOURCE,
        ],
        "note": (
            "F034 records a cited explainer of how code is executed "
            "and the mechanisms that make computers and AI work. "
            "This is not a finished wish, and mock output does not "
            "make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F034 tool never does either."""
    return False
