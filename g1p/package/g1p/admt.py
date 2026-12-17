"""Colorado Revised AI Act (SB26-189, effective Jan 1, 2027) ADMT governance."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Sequence

DEFAULT_CONSEQUENTIAL_DOMAINS: tuple[str, ...] = (
    "credit",
    "lending",
    "employment",
    "housing",
    "insurance",
    "healthcare",
    "education_admissions",
    "legal_services",
)


@dataclass(frozen=True)
class ADMTAssessment:
    is_consequential: bool
    domain: str
    decision: str  # "allow" | "require_human_review" | "block"
    consumer_notice_required: bool
    human_review_required: bool
    opt_out_available: bool
    missing_controls: list[str] = field(default_factory=list)
    regulation: str = "Colorado Revised AI Act (SB26-189, effective 2027-01-01)"


def assess_admt_decision(
    domain: str,
    *,
    consumer_notice_provided: bool = False,
    human_review_available: bool = False,
    human_reviewer_approved: bool = False,
    opt_out_offered: bool = False,
    consequential_domains: Sequence[str] = DEFAULT_CONSEQUENTIAL_DOMAINS,
    extra_context: Mapping[str, object] | None = None,
) -> ADMTAssessment:
    """Assess Automated Decision-Making Technology (ADMT) usage in consequential decisions."""
    normalized_domain = domain.strip().lower()
    domain_set = {d.strip().lower() for d in consequential_domains}
    is_consequential = normalized_domain in domain_set or bool(
        extra_context and extra_context.get("consequential")
    )

    if not is_consequential:
        return ADMTAssessment(
            is_consequential=False,
            domain=normalized_domain,
            decision="allow",
            consumer_notice_required=False,
            human_review_required=False,
            opt_out_available=opt_out_offered,
        )

    missing: list[str] = []
    if not consumer_notice_provided:
        missing.append("consumer_notice_provided")
    if not human_review_available:
        missing.append("human_review_available")
    if not opt_out_offered:
        missing.append("opt_out_offered")

    if missing:
        return ADMTAssessment(
            is_consequential=True,
            domain=normalized_domain,
            decision="block",
            consumer_notice_required=True,
            human_review_required=True,
            opt_out_available=opt_out_offered,
            missing_controls=missing,
        )

    if not human_reviewer_approved:
        return ADMTAssessment(
            is_consequential=True,
            domain=normalized_domain,
            decision="require_human_review",
            consumer_notice_required=True,
            human_review_required=True,
            opt_out_available=True,
            missing_controls=["human_reviewer_approved"],
        )

    return ADMTAssessment(
        is_consequential=True,
        domain=normalized_domain,
        decision="allow",
        consumer_notice_required=True,
        human_review_required=True,
        opt_out_available=True,
    )
