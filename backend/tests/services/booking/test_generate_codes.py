from services.booking.service import CODE_ALPHABET, generate_booking_code


def test_code_has_prefix_and_default_length():
    code = generate_booking_code()
    assert code.startswith("BS-")
    assert len(code) == len("BS-") + 6


def test_code_respects_custom_length():
    assert len(generate_booking_code(length=10)) == len("BS-") + 10


def test_code_only_uses_allowed_characters():
    # Many samples, because one random code could pass by luck
    for _ in range(200):
        body = generate_booking_code()[3:]  # drop the "BS-"
        assert set(body) <= set(CODE_ALPHABET)


def test_code_never_contains_confusing_characters():
    # Tests the *intent* of your comment: no I/O or 0/1
    for _ in range(200):
        body = generate_booking_code()[3:]
        assert not set(body) & set("IO01")


def test_codes_are_not_all_the_same():
    codes = {generate_booking_code() for _ in range(100)}
    assert len(codes) == 100  # a set drops duplicates, so 100 = all unique
