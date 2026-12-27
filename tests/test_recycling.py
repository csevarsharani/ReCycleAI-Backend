from app.services.recycling_service import get_guidance


def test_recycling_guidance_is_category_specific():
    result = get_guidance("plastic")
    assert result["category"] == "plastic"
    assert result["instructions"]
    assert result["disposal"]
    assert "location" in result["location_note"].lower()


def test_unknown_category_is_rejected():
    try:
        get_guidance("unknown")
    except ValueError:
        pass
    else:
        raise AssertionError("Unknown category was accepted")
