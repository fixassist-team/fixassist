from datetime import date
from decimal import Decimal

from mini_claim.claims import Claim, LineItem
from mini_claim.policy import Policy


def test_summary_report():
    from mini_claim.report import summarize          # import trong thân test: lỗi ở B là exception, không phải lỗi collect
    p = Policy("P1", "Nguyễn Văn A", date(2026, 1, 1), date(2026, 12, 31), Decimal("10000000"), Decimal("0"))
    c = Claim("C1", "P1", "BV-A01", [LineItem("KB01", "Khám bệnh", Decimal("1000000"), date(2026, 6, 15))], [])
    s = summarize(c, p)
    assert s["payout"] == "1.000.000 đ"
    assert s["total"] == "1.000.000 đ"
    assert s["excluded_facility"] is False
