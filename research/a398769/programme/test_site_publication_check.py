from copy import deepcopy
from site_publication_check import STRANDS, check


def cases():
    plan = {"startsAt": "2026-12-11T08:00:00+00:00", "endsAt": "2026-12-18T08:00:00+00:00",
            "slots": dict(analytical=6, wider=4, alternative=2, computational=1, verification=1), "total": 14}
    exp = dict(projectId="p", sourceCommit="c", deploymentId="d", version=20,
               completedRun={"completedAt": "2026-12-11T20:15:00Z", "reviewStatus": "verified"},
               verifiedReview={"findingId": "review", "completedAt": "2026-12-11T20:14:00Z"},
               milestoneCount=1, scheduledReview="2026-12-11T20:00:00Z", plan=plan,
               strands={k: dict(advance="Exact verified result", date="2026-12-11" if k == "analytical" else "2026-12-03",
                                evidence="https://example.test/evidence/" + k) for k in STRANDS})
    shares = dict(analytical=43, wider=29, alternative=14, computational=7, verification=7)
    live = deepcopy(exp)
    live.update(checkedAt="2026-12-11T20:18:00Z", authenticatedRenderedReadback=True, ownerOnly=True,
                mcpReadOnly=True, deploymentStatus="succeeded",
                plan=dict(label="Planned review slots", cards=shares.copy(), summary=shares.copy(), endsAt=plan["endsAt"]))
    return exp, live


def test_exact_view_matches_even_when_some_findings_are_old():
    assert not check(*cases())


def test_native_success_does_not_hide_stale_fields():
    e, l = cases()
    l["plan"]["cards"]["analytical"] = 35
    l["strands"]["analytical"]["date"] = "2026-12-03"
    assert len(check(e, l)) == 2


def test_expired_plan_cannot_still_be_current():
    e, l = cases()
    l["checkedAt"] = "2026-12-18T08:30:00Z"
    assert check(e, l)
    l["plan"] = None
    assert not check(e, l)


def test_newer_unverified_record_does_not_replace_last_verified():
    e, l = cases()
    for obj in (e, l):
        obj["completedRun"]["reviewStatus"] = "unverified"
    assert not check(e, l)
    l["verifiedReview"] = None
    assert check(e, l)


def test_old_run_cannot_pass_with_matching_old_payload():
    e, l = cases()
    for obj in (e, l):
        obj["completedRun"]["completedAt"] = "2026-12-11T08:15:00Z"
    assert check(e, l)


def test_rejects_unverified_live_view_and_wrong_native_source():
    e, l = cases()
    l["authenticatedRenderedReadback"] = False
    l["sourceCommit"] = "different"
    assert len(check(e, l)) == 2


def test_explicit_unknown_is_honest_but_a_missing_card_is_not():
    e, l = cases()
    e["strands"]["wider"] = dict(advance=None, date=None, evidence=None)
    l["strands"]["wider"] = e["strands"]["wider"].copy()
    assert not check(e, l)
    del l["strands"]["wider"]
    assert check(e, l)
