from app.utils.mask import mask_email, mask_phone


def test_mask_phone_standard():
    assert mask_phone("13800138000") == "138****8000"


def test_mask_phone_short_and_empty():
    assert mask_phone("12345") == "*****"
    assert mask_phone("") == ""


def test_mask_email():
    assert mask_email("zhangsan@example.com") == "zh***@example.com"
    assert mask_email("a@b.com") == "a***@b.com"
    assert mask_email("") == ""
    assert mask_email("invalid") == "invalid"
