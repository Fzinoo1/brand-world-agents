from brandworld.skills import REQUIRED_SECTIONS, load_skills

EXPECTED = {
    "trend-scan",
    "concept-development",
    "synthetic-audience-test",
    "brief-writer",
    "brand-check",
}


def test_all_skills_present():
    assert set(load_skills()) == EXPECTED


def test_every_skill_has_required_sections_and_io():
    for skill in load_skills().values():
        for heading in REQUIRED_SECTIONS:
            assert skill.section(heading), f"{skill.name} missing '{heading}'"
        assert skill.inputs and skill.outputs and skill.agent


def test_synthetic_skill_says_it_is_not_research():
    body = load_skills()["synthetic-audience-test"].body.lower()
    assert "not research" in body
