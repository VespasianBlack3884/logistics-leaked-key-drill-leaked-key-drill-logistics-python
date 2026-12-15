from src.leak_drill import ShipmentEvent, ShipmentException, decision


def test_leaked_key_selects_report_and_rotate() -> None:
    event = ShipmentEvent("SHP-1042", "delivered", "receipt-1042.pdf")
    assert decision(ShipmentException(event, "leaked_key", "external report")) == "report_and_rotate"
