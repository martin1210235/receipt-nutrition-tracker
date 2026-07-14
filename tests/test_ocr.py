from backend.ocr import parse_receipt_text


def test_parses_simple_qty_x_price_line():
    text = "MLEKO POLOTUCNE 1L  2 x 24,90  49,80"
    lines = parse_receipt_text(text)

    assert len(lines) == 1
    assert lines[0].raw_text == "MLEKO POLOTUCNE 1L"
    assert lines[0].quantity == 2
    assert lines[0].unit_price == 24.90
    assert lines[0].total_price == 49.80


def test_parses_single_item_line_without_quantity():
    text = "CHLEB KMINOVY  32,50"
    lines = parse_receipt_text(text)

    assert len(lines) == 1
    assert lines[0].raw_text == "CHLEB KMINOVY"
    assert lines[0].quantity == 1.0
    assert lines[0].total_price == 32.50


def test_skips_summary_and_metadata_lines():
    text = "\n".join(
        [
            "CELKEM K UHRADE  156,40",
            "DPH 21%  27,10",
            "HOTOVOST  200,00",
        ]
    )
    lines = parse_receipt_text(text)

    assert lines == []


def test_skips_blank_and_short_lines():
    text = "\n\nab\n"
    assert parse_receipt_text(text) == []
