"""Data contracts shared by every agent (the 'evidence contract' of the proposal, Section 4.2)."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Label(str, Enum):
    MET = "Preliminarily Met"          # UI shows "Met"; always means preliminary
    NOT_MET = "Not Met"
    NEEDS_CLARIFICATION = "Needs Clarification"
    CONFLICT = "Conflict"
    NOT_VERIFIED = "Could Not Be Verified"


class PackageLabel(str, Enum):
    ELIGIBLE = "Preliminarily Eligible"
    NEEDS_ADDITIONS = "Needs Additions"
    HARD_TO_MEET = "Hard to Meet"


class Op(str, Enum):
    GE = ">="
    LE = "<="
    EQ = "=="
    RANGE = "range"


@dataclass
class Requirement:
    req_id: str
    item: str                 # e.g. "operating_table"
    attr: str                 # e.g. "table_width_with_rails"
    op: Op
    val: Optional[float]      # threshold T (for RANGE: lower bound T1)
    unit: str
    req_page: int
    val_hi: Optional[float] = None   # upper bound T2 for RANGE
    tol: float = 0.0                 # tolerance delta written in the bidding documents (T +/- delta)
    mandatory: bool = True
    department: str = "technical"    # technical | legal | finance


@dataclass
class Evidence:
    """One passage found in the company's repository or the catalogue."""
    source: str               # "bid" | "catalogue" | ...
    page: int
    text: str
    value: Optional[float] = None    # offered value X
    unit: Optional[str] = None
    tol: Optional[float] = None      # offered tolerance Delta, None if the source states none
    confidence: float = 1.0          # deterministic signal, NOT the LLM's self-reported score
    quote: str = ""


@dataclass
class RowResult:
    req_id: str
    label: Label
    reason: str
    calc: str = ""
    citations: list[str] = field(default_factory=list)
    mandatory: bool = True
    log: list[str] = field(default_factory=list)
