"""Avto-to'ldiruvchini rasmiy formaga o'xshash soxta HTML sahifada tekshirish."""
import json
import os

import pytest

from filler.__main__ import HERE, fill_visible
from filler.values import form_values

sync_api = pytest.importorskip("playwright.sync_api")

PART_ONE = """
<form>
 <label for=ln>Last/Family Name</label><input id=ln>
 <label for=fn>First Name</label><input id=fn>
 <label for=mn>Middle Name</label><input id=mn>
 <input type=checkbox id=nomn><label for=nomn>No Middle Name</label>
 <input type=radio name=g id=gm><label for=gm>Male</label>
 <input type=radio name=g id=gf><label for=gf>Female</label>
 <label for=bm>Month</label><select id=bm><option></option><option>Jan</option><option>Feb</option><option>Mar</option></select>
 <label for=bd>Day</label><input id=bd>
 <label for=by>Year</label><input id=by>
 <label for=bc>City Where You Were Born</label><input id=bc>
 <label for=bco>Country Where You Were Born</label>
   <select id=bco><option></option><option>UNITED STATES</option><option>UZBEKISTAN</option></select>
 <label for=photo>Entrant Photograph</label><input type=file id=photo>
 <label for=em>E-mail Address</label><input id=em>
 <label for=em2>Confirm E-mail Address</label><input id=em2>
 <input type=radio name=ed id=ed5><label for=ed5>University degree</label>
</form>
"""

PART_TWO = """
<form>
 <h3>Spouse</h3>
 <label for=l0>Last/Family Name</label><input id=l0>
 <label for=f0>First Name</label><input id=f0>
 <input type=radio name=g0 id=m0><label for=m0>Male</label><input type=radio name=g0 id=w0><label for=w0>Female</label>
 <h3>Child 1</h3>
 <label for=l1>Last/Family Name</label><input id=l1>
 <label for=f1>First Name</label><input id=f1>
 <input type=radio name=g1 id=m1><label for=m1>Male</label><input type=radio name=g1 id=w1><label for=w1>Female</label>
</form>
"""

APP = {
    "id": 1, "season": "DV-2028",
    "main": {"last_name": "KARIMOV", "first_name": "ALISHER", "middle_name": "", "gender": "Male",
             "birth_date": "1995-03-25", "birth_city": "Samarkand", "birth_country": "Uzbekistan",
             "photo": "main.photo.jpg", "email": "ali@mail.uz", "education": "University degree"},
    "spouse": {"last_name": "KARIMOVA", "first_name": "MALIKA", "gender": "Female"},
    "children": [{"last_name": "KARIMOV", "first_name": "SARDOR", "gender": "Male"}],
}


@pytest.fixture(scope="module")
def page():
    with sync_api.sync_playwright() as p:
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("PW_CHROMIUM") or None)
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"chromium yo'q: {e}")
        yield browser.new_page()
        browser.close()


def test_fill_part_one_and_two(page, tmp_path):
    (tmp_path / "main.photo.jpg").write_bytes(b"\xff\xd8\xff")
    selectors = json.loads((HERE / "selectors.json").read_text(encoding="utf-8"))
    values = form_values(APP, tmp_path)
    done: set = set()

    page.set_content(PART_ONE)
    remaining = fill_visible(page, selectors, values, done, "main")
    assert page.input_value("#ln") == "KARIMOV"
    assert page.input_value("#mn") == ""
    assert page.is_checked("#nomn")
    assert page.is_checked("#gm")
    assert page.eval_on_selector("#bm", "e => e.selectedOptions[0].text") == "Mar"
    assert page.input_value("#bd") == "25" and page.input_value("#by") == "1995"
    assert page.eval_on_selector("#bco", "e => e.value") == "UZBEKISTAN"
    assert page.eval_on_selector("#photo", "e => e.files.length") == 1
    assert page.input_value("#em2") == "ali@mail.uz"
    assert page.is_checked("#ed5")
    assert not any(k.startswith("person.") for k, _, _ in remaining)

    page.set_content(PART_TWO)
    fill_visible(page, selectors, values, done, "person")
    assert page.input_value("#l0") == "KARIMOVA" and page.input_value("#f1") == "SARDOR"
    assert page.is_checked("#w0") and page.is_checked("#m1")
