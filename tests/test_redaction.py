
from libs.privacy.redaction import Redactor

def test_phone_mask():
    r = Redactor()
    text = "Call me at (415) 555-1212 or +1-212-555-0100."
    out = r.redact(text).text
    assert "X" in out and "(" in out and ")" in out and "-" in out

def test_date_mask():
    r = Redactor()
    text = "Admitted on Jan 02, 2020 and discharged 03/15/2021."
    out = r.redact(text).text
    assert "Jan XX, XXXX" in out
    assert "/XX/XXXX" in out
