"""T-145: khuôn prompt ảnh, bộ kiểm, hàm ghép (``seo_app/images/prompt.py``).

Lá Chắn: LC-T140-9 (bộ kiểm prompt cuối), LC-T141-18 (khuôn ``Literal``, ngân sách 900/600/200,
mệnh đề đầu ≤ 60, ``summary_vi``), LC-T153-1 (chữ an toàn trong mã, chép đúng từng ký tự; mục
``[image_prompt]`` chỉ bổ sung), LC-T153-2 (đuôi theo thành phần 6), LC-T153-4 (ba ví dụ tốt là ca
test của hàm ghép), LC-T153-5 (đọc ``[image_prompt]`` chịu lỗi). Không gọi AI, không mạng.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from seo_app.content.models import ImageDetail, ImagePromptSpec
from seo_app.content.rules import AltRules
from seo_app.images import prompt as p
from seo_app.images.prompt import ImagePromptRules, PromptError, PromptExample

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs" / "team" / "reports"


def _report(name: str) -> str:
    return (REPORTS / name).read_text(encoding="utf-8")


def _text_block_after(text: str, marker: str) -> str:
    start = text.index(marker)
    begin = text.index("```text\n", start) + len("```text\n")
    return text[begin : text.index("\n```", begin)]


def spec(**changes) -> ImagePromptSpec:
    """Ví dụ tốt 1 của T-153 (bản lề cổng gỉ), đổi vài trường nếu cần."""
    data = {
        "subject": "a rusted hinge on a black wrought iron gate",
        "material": "flat steel bars, chipped matte black paint",
        "condition": "a gloved hand brushing grease onto the hinge pin",
        "details": [
            ImageDetail(position="Foreground center", detail="the freshly greased hinge knuckle"),
            ImageDetail(position="Midground left", detail="a small open tin of grease"),
        ],
        "people": "Only gloved hands in view",
        "setting": "a narrow alley behind the gate",
        "angle": "Eye-level",
        "shot": "close-up",
        "lens": "standard lens",
        "lighting": "soft daylight",
        "composition": "softly blurred background",
        "colors": "black, rust orange, grey",
    }
    data.update(changes)
    return ImagePromptSpec(**data)


EXAMPLE_2 = {
    "subject": "the lower slats of a roller shutter door",
    "material": "galvanized steel slats, pale grey finish",
    "condition": "the bottom slat jammed and bent inside the side guide rail",
    "details": [
        ImageDetail(position="Foreground right", detail="the dented edge of the guide rail"),
        ImageDetail(position="Background center", detail="a tiled floor in shade"),
    ],
    "people": "Empty scene",
    "setting": "the ground floor front of a townhouse",
    "angle": "Low-angle",
    "shot": "close-up",
    "lens": "short telephoto lens",
    "lighting": "overcast daylight",
    "composition": "rule of thirds",
    "colors": "silver and dark grey",
}
EXAMPLE_3 = {
    "subject": "the worn bottom wheel of a sliding steel gate",
    "material": "cast iron wheel, black painted gate frame",
    "condition": "the gate raised on a jack, the old wheel taken off",
    "details": [
        ImageDetail(position="Foreground left", detail="a new grooved wheel on the ground"),
        ImageDetail(position="Midground center", detail="the gate track along the driveway"),
    ],
    "people": "A distant figure, back turned",
    "setting": "a paved driveway in front of a house",
    "angle": "Eye-level",
    "shot": "medium shot",
    "lens": "wide-angle lens",
    "lighting": "warm afternoon sun",
    "composition": "subject centered",
    "colors": "black, grey, warm beige",
}


# ----------------------------------------------------------------- chữ an toàn (LC-T153-1)


def test_safety_constants_are_copied_exactly_from_t153():
    row = r"\| `(IMAGE_[A-Z_]+)` \| `([^`]+)` \| \d+ \|"
    table = dict(re.findall(row, _report("T-153-ngoi-but.md")))
    assert table["IMAGE_STYLE"] == p.IMAGE_STYLE
    assert table["IMAGE_SAFETY_LEAD"] == p.IMAGE_SAFETY_LEAD
    assert table["IMAGE_SAFETY_TAIL"] == p.IMAGE_SAFETY_TAIL
    (empty_tail,) = re.findall(
        r"\| `IMAGE_SAFETY_TAIL_EMPTY`[^|]*\| `([^`]+)`", _report("T-153-la-chan.md")
    )
    assert empty_tail == p.IMAGE_SAFETY_TAIL_EMPTY


def test_system_prompt_is_copied_exactly_from_t153():
    handed_over = _text_block_after(
        _report("T-153-ngoi-but.md"), "**Lời dặn hệ thống của việc chữ ảnh**"
    )
    assert handed_over == p.IMAGE_TEXT_SYSTEM
    assert len(p.IMAGE_TEXT_SYSTEM) == 1658


def test_safety_constants_fit_their_budgets_and_pass_the_checker():
    assert (len(p.IMAGE_STYLE), len(p.IMAGE_SAFETY_LEAD)) == (48, 54)
    assert len(p.IMAGE_SAFETY_LEAD) <= p.LEAD_LIMIT == 60
    assert len(p.IMAGE_SAFETY_TAIL) == 142 and len(p.IMAGE_SAFETY_TAIL_EMPTY) == 108
    assert max(len(p.IMAGE_SAFETY_TAIL), len(p.IMAGE_SAFETY_TAIL_EMPTY)) <= p.TAIL_LIMIT == 200
    fixed = (p.IMAGE_STYLE, p.IMAGE_SAFETY_LEAD, p.IMAGE_SAFETY_TAIL, p.IMAGE_SAFETY_TAIL_EMPTY)
    for text in fixed:
        assert p.prompt_problem(text) is None, text
    assert "person" not in p.IMAGE_SAFETY_TAIL_EMPTY


def test_choice_lists_are_exactly_the_t153_values():
    assert p.POSITIONS == (
        "Foreground left", "Foreground center", "Foreground right",
        "Midground left", "Midground center", "Midground right",
        "Background left", "Background center", "Background right",
    )  # fmt: skip
    assert p.PEOPLE == ("Empty scene", "Only gloved hands in view", "A distant figure, back turned")
    assert p.ANGLES == ("Eye-level", "Low-angle", "High-angle", "Top-down")
    assert p.SHOTS == ("close-up", "medium shot", "wide shot")
    assert p.LENSES == ("wide-angle lens", "standard lens", "short telephoto lens", "macro lens")
    assert p.LIGHTINGS == (
        "soft daylight", "overcast daylight", "warm afternoon sun", "workshop lighting",
        "warm indoor lighting",
    )  # fmt: skip
    assert p.COMPOSITIONS == (
        "subject centered", "rule of thirds", "softly blurred background", "symmetrical framing",
    )  # fmt: skip
    every = (*p.POSITIONS, *p.PEOPLE, *p.ANGLES, *p.SHOTS, *p.LENSES, *p.LIGHTINGS, *p.COMPOSITIONS)
    assert len(every) == 32
    assert set(p.CHOICE_LABELS_VI) == set(every)
    for value in every:
        assert p.prompt_problem(value) is None, value


# ----------------------------------------------------------------- ghép (LC-T153-4, -2)


def _assembled_examples() -> list[str]:
    text = _report("T-153-ngoi-but.md")
    found = []
    for marker in ("Ghép xong (653", "Ghép xong (645", "Ghép xong (673"):
        found.append(_text_block_after(text, marker))
    return found


def test_the_three_good_examples_compose_exactly():
    first, second, third = _assembled_examples()
    assert p.compose_prompt(spec()) == first and len(first) == 653
    assert p.compose_prompt(ImagePromptSpec(**EXAMPLE_3)) == third and len(third) == 673
    # Ví dụ 2 là cảnh không người: đuôi bản không có vế người (LC-T153-2, cách a). Ngòi Bút ghép
    # với đuôi đầy đủ (645 ký tự); đổi đuôi thì trùng từng ký tự.
    empty_scene = p.compose_prompt(ImagePromptSpec(**EXAMPLE_2))
    assert empty_scene.endswith(" " + p.IMAGE_SAFETY_TAIL_EMPTY) and len(empty_scene) == 611
    assert empty_scene.replace(p.IMAGE_SAFETY_TAIL_EMPTY, p.IMAGE_SAFETY_TAIL) == second


def test_composed_prompt_order_puts_the_main_idea_first():
    prompt = p.compose_prompt(spec())
    assert prompt.startswith(f"{p.IMAGE_STYLE} {p.IMAGE_SAFETY_LEAD} A rusted hinge on a black")
    positions = [
        prompt.index(text)
        for text in (
            "A rusted hinge",
            "flat steel bars",
            "a gloved hand brushing",
            "Foreground center: the freshly greased hinge knuckle.",
            "Midground left: a small open tin of grease.",
            "Only gloved hands in view.",
            "A narrow alley behind the gate.",
            "Eye-level close-up, standard lens, soft daylight, softly blurred background.",
            "Colors: black, rust orange, grey.",
            p.IMAGE_SAFETY_TAIL,
        )
    ]
    assert positions == sorted(positions)
    assert prompt.endswith(" " + p.IMAGE_SAFETY_TAIL)


@pytest.mark.parametrize("people", list(p.PEOPLE), ids=["trong", "tay", "xa"])
def test_tail_follows_component_six(people):
    prompt = p.compose_prompt(spec(people=people))
    tail = p.IMAGE_SAFETY_TAIL_EMPTY if people == "Empty scene" else p.IMAGE_SAFETY_TAIL
    assert prompt.endswith(" " + tail)
    assert prompt.count("Clean unmarked metal") == 1


def test_trailing_dots_of_a_field_do_not_double_up():
    prompt = p.compose_prompt(spec(subject="a rusted hinge. ", colors="black, grey."))
    assert "A rusted hinge, flat steel bars" in prompt
    assert "Colors: black, grey. " in prompt
    assert ".." not in prompt


def test_zero_details_are_allowed():
    prompt = p.compose_prompt(spec(details=[]))
    assert "Foreground" not in prompt and "Midground" not in prompt
    assert p.check_final_prompt(prompt) == prompt


# ----------------------------------------------------------------- trần từng trường, ngân sách

LONG_FIELDS = [
    ("subject", 80),
    ("material", 60),
    ("condition", 80),
    ("setting", 60),
    ("colors", 30),
]


def _words(length: int) -> str:
    text = ("grey steel " * length)[:length].strip()
    return text + "y" * (length - len(text))


@pytest.mark.parametrize("field, limit", LONG_FIELDS, ids=[name for name, _ in LONG_FIELDS])
def test_each_free_field_has_its_own_limit(field, limit):
    assert len(_words(limit)) == limit
    p.compose_prompt(spec(**{field: _words(limit)}))  # đúng trần: được
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(**{field: _words(limit + 1)}))
    assert (info.value.code, info.value.field) == ("long", field)


def test_detail_limit_and_at_most_three_details():
    ok = ImageDetail(position="Background left", detail=_words(40))
    p.compose_prompt(spec(details=[ok]))
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(details=[ok.model_copy(update={"detail": _words(41)})]))
    assert (info.value.code, info.value.field) == ("long", "details")
    four = [ImageDetail(position="Background left", detail="a wheel")] * 4
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(details=four))
    assert info.value.code == "too_many"


@pytest.mark.parametrize(
    "field, value",
    [
        ("people", "Many people"),
        ("angle", "Drone view"),
        ("shot", "extreme close-up"),
        ("lens", "fisheye lens"),
        ("lighting", "neon light"),
        ("composition", "diagonal"),
    ],
    ids=["nguoi", "goc", "co", "ong", "sang", "bo-cuc"],
)
def test_choice_outside_the_list_is_refused_not_guessed(field, value):
    """Khuôn đã kiểm ``Literal``; dựng lách (``model_construct``) thì hàm ghép vẫn từ chối."""
    data = spec().model_dump()
    data[field] = value
    data["details"] = [ImageDetail(**detail) for detail in data["details"]]
    with pytest.raises(PromptError) as info:
        p.compose_prompt(ImagePromptSpec.model_construct(**data))
    assert (info.value.code, info.value.field) == ("choice", field)


def test_bad_detail_position_is_refused():
    bad = ImageDetail.model_construct(position="Top left", detail="a wheel")
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(details=[]).model_copy(update={"details": [bad]}))
    assert (info.value.code, info.value.field) == ("choice", "details")


def test_free_text_budget_of_600_and_whole_prompt_budget_of_900(monkeypatch):
    # Với trần từng trường, phần chữ tự do tối đa 430 ký tự, cả prompt tối đa 883: hai trần chung
    # chỉ chạm được khi trần riêng đổi. Hạ trần chung để thấy chốt có thật.
    longest = spec(
        subject=_words(80), material=_words(60), condition=_words(80), setting=_words(60),
        colors=_words(30),
        details=[ImageDetail(position="Foreground center", detail=_words(40))] * 3,
    )  # fmt: skip
    prompt = p.compose_prompt(longest)
    assert len(prompt) <= p.PROMPT_LIMIT == 900
    assert p.FREE_TEXT_LIMIT == 600
    monkeypatch.setattr(p, "FREE_TEXT_LIMIT", 429)
    with pytest.raises(PromptError) as info:
        p.compose_prompt(longest)
    assert info.value.code == "long"
    monkeypatch.setattr(p, "FREE_TEXT_LIMIT", 600)
    monkeypatch.setattr(p, "PROMPT_LIMIT", len(prompt) - 1)
    with pytest.raises(PromptError) as info:
        p.compose_prompt(longest)
    assert info.value.code == "long"


# ----------------------------------------------------------------- bộ kiểm (LC-T140-9)

TAN_PHU = "T\N{LATIN SMALL LETTER A WITH CIRCUMFLEX}n Ph\N{LATIN SMALL LETTER U WITH ACUTE}"
OPEN_QUOTED = "\N{LEFT DOUBLE QUOTATION MARK}OPEN\N{RIGHT DOUBLE QUOTATION MARK}"
BLOCKED = {
    # mã: (chữ, mã lý do)
    "so": ("a gate with two 50mm bolts", "digit"),
    "so-mu": ("a gate with bolts\N{SUPERSCRIPT TWO}", "digit"),
    "so-toan-khoan": ("a gate\N{FULLWIDTH DIGIT ONE}", "digit"),
    "so-dien-thoai": ("call the shop", None),  # không có số: không chặn
    "dien-thoai-so": ("a gate near 0909 123 456", "digit"),
    "tu-cam": ("a gate with a logo", "banned"),
    "tu-cam-hoa": ("a LOGO on the gate", "banned"),
    "tu-cam-so-nhieu": ("logos on the door", "banned"),
    "tu-cam-labeled": ("a labeled box", "banned"),
    "tu-cam-labelled": ("a labelled box", "banned"),
    "tu-cam-text": ("text on the wall", "banned"),
    "tu-cam-caption": ("a caption below", "banned"),
    "tu-cam-watermark": ("a faint watermark", "banned"),
    "tu-cam-banner": ("a shop banner", "banned"),
    "tu-cam-lettering": ("painted lettering", "banned"),
    "tu-cam-typography": ("bold typography", "banned"),
    "tu-cam-phone": ("a phone on a stool", "banned"),
    "tu-cam-website": ("a website screen", "banned"),
    "tu-cam-address": ("a street address", "banned"),
    "tu-cam-brand": ("a branded padlock", "banned"),
    "khong-cam-textured": ("a textured steel panel", None),
    "khong-cam-textile": ("a textile cover over the motor", None),
    "quan-khong-dau": ("a gate in Tan Phu", "area"),
    "quan-viet-dinh": ("a gate in TanPhu", "area"),
    "quan-co-dau": (f"a gate in {TAN_PHU}", "chars"),
    "quan-go-vap": ("a lane in Go Vap", "area"),
    "quan-thu-duc": ("a road in thu duc", "area"),
    "thanh-pho": ("a street in Saigon", "area"),
    "tinh": ("a yard in Binh Duong", "area"),
    "link-www": ("see www.example.org", "link"),
    "link-mien": ("visit example.org for more", "link"),
    "link-http": ("http://example.org gate", "link"),
    "email": ("mail info@example.org", "chars"),
    "doanh-nghiep": ("a Pro-Metal worker", "business"),
    "doanh-nghiep-lien": ("a prometal gate", "business"),
    "doanh-nghiep-cach": ("a pro metal gate", "business"),
    "ten-mien": ("the suachuacuasat gate", "business"),
    "vo-hinh": ("a gate\N{ZERO WIDTH SPACE}hinge", "hidden"),
    "gach-mem": ("a gate\N{SOFT HYPHEN}hinge", "hidden"),
    "dao-huong": ("a gate \N{RIGHT-TO-LEFT OVERRIDE}egnih", "hidden"),
    "dau-trai-phai": ("a gate\N{LEFT-TO-RIGHT MARK}", "hidden"),
    "bom": ("\N{ZERO WIDTH NO-BREAK SPACE}a gate", "hidden"),
    "noi-chu": ("a ga\N{COMBINING GRAPHEME JOINER}te", "hidden"),
    "chu-lap-hangul": ("a gate\N{HANGUL FILLER}", "hidden"),
    "xuong-dong": ("a gate\na hinge", "lines"),
    "ve-dong": ("a gate\ra hinge", "lines"),
    "ngat-dong-unicode": ("a gate\N{LINE SEPARATOR}a hinge", "lines"),
    "ngoac-kep": ('a sign that says "OPEN"', "chars"),
    "ngoac-kep-cong": (f"a sign {OPEN_QUOTED}", "chars"),
    "chu-co-dau": ("a caf\N{LATIN SMALL LETTER E WITH ACUTE} awning", "chars"),
    "chu-kirin": ("a l\N{CYRILLIC SMALL LETTER O}go", "chars"),
    "cach-khong-ngat": ("a\N{NO-BREAK SPACE}gate", "chars"),
    "the-html": ("a <b>gate</b>", "chars"),
    "rong": ("   ", "empty"),
}  # fmt: skip


@pytest.mark.parametrize("text, code", list(BLOCKED.values()), ids=list(BLOCKED))
def test_checker_reasons(text, code):
    assert p.prompt_problem(text) == code


@pytest.mark.parametrize(
    "text, code",
    [(text, code) for text, code in BLOCKED.values() if code is not None],
    ids=[name for name, (_, code) in BLOCKED.items() if code is not None],
)
def test_a_blocked_field_stops_the_whole_prompt(text, code):
    """Bộ kiểm chạy trên từng trường tự do: một trường sai thì không có prompt nào."""
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(condition=text))
    assert (info.value.code, info.value.field) == (code, "condition")
    if text.strip():
        assert text.strip() not in str(info.value)  # câu báo không chép chữ của prompt
    assert str(info.value).endswith(p.REWRITE_HINT)


def test_typographic_apostrophe_and_dashes_are_allowed():
    text = "the gate\N{RIGHT SINGLE QUOTATION MARK}s hinge \N{EN DASH} rusty \N{EM DASH} old"
    assert p.prompt_problem(text) is None


def test_every_problem_code_has_a_vietnamese_message():
    for code in (
        "empty", "lines", "hidden", "digit", "chars", "link", "business", "area", "banned",
        "long", "choice", "too_many", "frame",
    ):  # fmt: skip
        assert code in p.PROMPT_PROBLEMS  # có câu riêng, không rơi vào câu mặc định
        assert p.prompt_message(code) == f"{p.PROMPT_PROBLEMS[code]} Viết lại prompt."
    assert len(set(p.PROMPT_PROBLEMS.values())) == len(p.PROMPT_PROBLEMS)


# ----------------------------------------------------------------- sửa tay, kiểm trước khi gửi


def test_hand_edited_body_is_wrapped_and_rechecked():
    body = p.prompt_body(p.compose_prompt(spec()))
    assert body.startswith("A rusted hinge") and body.endswith("Colors: black, rust orange, grey.")
    edited = body.replace("soft daylight", "warm afternoon sun")
    prompt = p.wrap_prompt(edited)
    assert prompt == f"{p.IMAGE_STYLE} {p.IMAGE_SAFETY_LEAD} {edited} {p.IMAGE_SAFETY_TAIL}"
    assert p.wrap_prompt(edited, empty_scene=True).endswith(" " + p.IMAGE_SAFETY_TAIL_EMPTY)
    assert p.check_final_prompt(prompt) == prompt


@pytest.mark.parametrize(
    "body, code",
    [
        ("A gate with 2 hinges.", "digit"),
        ("A gate in Tan Phu.", "area"),
        ("A gate with a logo.", "banned"),
        ("A gate.\nA hinge.", "lines"),
        ("", "empty"),
        ("a" * 601, "long"),
    ],
    ids=["so", "quan", "tu-cam", "hai-dong", "rong", "dai"],
)
def test_hand_edited_body_that_fails_is_never_wrapped(body, code):
    with pytest.raises(PromptError) as info:
        p.wrap_prompt(body)
    assert (info.value.code, info.value.field) == (code, "body")


def test_final_check_keeps_the_prompt_exactly():
    prompt = p.compose_prompt(ImagePromptSpec(**EXAMPLE_2))
    assert p.check_final_prompt(prompt) is prompt


@pytest.mark.parametrize(
    "change",
    ["bo-duoi", "bo-menh-de", "bo-kieu-anh", "chen-so", "chen-tu-cam", "khong-phai-chu", "dai"],
)
def test_final_check_refuses_a_tampered_prompt(change):
    """Prompt đọc từ nháp là dữ liệu chưa tin cậy: thiếu khung của mã hay có chữ cấm thì không gửi
    (B.4 của Lá Chắn T-142)."""
    prompt = p.compose_prompt(spec())
    tampered = {
        "bo-duoi": prompt.replace(" " + p.IMAGE_SAFETY_TAIL, ""),
        "bo-menh-de": prompt.replace(p.IMAGE_SAFETY_LEAD + " ", ""),
        "bo-kieu-anh": prompt.replace(p.IMAGE_STYLE + " ", ""),
        "chen-so": prompt.replace("soft daylight", "soft daylight at 5pm"),
        "chen-tu-cam": prompt.replace("soft daylight", "soft daylight, brand logo"),
        "khong-phai-chu": None,
        "dai": prompt.replace("Colors:", "Colors: " + "grey " * 60 + ","),
    }[change]
    expected = {"chen-so": "digit", "chen-tu-cam": "banned", "dai": "long"}.get(change, "frame")
    with pytest.raises(PromptError) as info:
        p.check_final_prompt(tampered)
    assert info.value.code == expected


def test_prompt_body_of_foreign_text_is_empty():
    assert p.prompt_body("A gate.") == ""
    assert p.prompt_body(None) == ""
    assert p.prompt_body(f"{p.IMAGE_STYLE} {p.IMAGE_SAFETY_LEAD} A gate.") == ""


# SL-T145-4 (lượt 2): mọi đường kiểm độ dài TRƯỚC bộ kiểm. Chữ dài hơn trần dò link của has_link
# (1000 ký tự) bị bộ kiểm coi là «có link»; chữ quá trần mà còn lỗi khác cũng báo «dài quá».
LONG_WITH_DIGIT = "a gate with 2 hinges " * 60


@pytest.mark.parametrize("size", [700, 1260], ids=["duoi-1000", "tren-1000"])
def test_too_long_is_reported_before_other_problems_on_every_path(size):
    text = LONG_WITH_DIGIT[:size].strip()
    assert len(text) > p.FREE_TEXT_LIMIT and p.prompt_problem(text) == "digit"
    with pytest.raises(PromptError) as info:
        p.wrap_prompt(text)
    assert (info.value.code, info.value.field) == ("long", "body")
    with pytest.raises(PromptError) as info:
        p.compose_prompt(spec(setting=text))
    assert (info.value.code, info.value.field) == ("long", "setting")
    framed = f"{p.IMAGE_STYLE} {p.IMAGE_SAFETY_LEAD} {text} {p.IMAGE_SAFETY_TAIL}"
    assert len(framed) > p.PROMPT_LIMIT
    with pytest.raises(PromptError) as info:
        p.check_final_prompt(framed)
    assert info.value.code == "long"


# ----------------------------------------------------------------- summary_vi (LC-T153-3)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Bản lề cổng sắt đen bị gỉ, nền hẻm mờ", "Bản lề cổng sắt đen bị gỉ, nền hẻm mờ"),
        ("Bản lề\ncổng   gỉ", "Bản lề cổng gỉ"),
        ("Xem thêm tại suachuacuasat.com", ""),
        ("Gọi 0909 123 456 để được tư vấn", ""),
        ("Gửi thư về info@example.org nhé", ""),
        ("<b>Bản lề</b> gỉ", "Bản lề gỉ"),
    ],
    ids=["thuong", "nhieu-dong", "link", "so-dien-thoai", "email", "the-html"],
)
def test_summary_is_filtered_like_alt(text, expected):
    assert p.clean_summary(text) == expected


def test_summary_is_cut_at_a_word_boundary():
    summary = p.clean_summary("Bản lề cổng sắt bị gỉ " * 20)
    assert len(summary) <= p.SUMMARY_LIMIT == 140
    assert not summary.endswith(" ") and "Bản lề cổng sắt bị gỉ " in summary


# ----------------------------------------------------------------- [image_prompt] (LC-T153-5)


def _toml(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "content.toml"
    path.write_text(body, encoding="utf-8")
    return path


def test_real_config_rules_and_examples_are_read():
    rules = p.load_image_prompt_rules()
    assert rules.problem == ""
    assert len(rules.rules) == 11 and len(rules.examples) == 3
    assert all(example.bad and example.why for example in rules.examples)


def test_missing_section_means_no_extra_rules(tmp_path):
    rules = p.load_image_prompt_rules(_toml(tmp_path, "[alt]\nmax_chars = 125\n"))
    assert rules == ImagePromptRules()


BROKEN_CONFIGS = {
    "muc-la-chu": 'image_prompt = "x"\n',
    "rules-la-so": "[image_prompt]\nrules = 5\n",
    "rules-co-so": '[image_prompt]\nrules = ["a", 5]\n',
    "examples-la-chu": '[image_prompt]\nexamples = "x"\n',
    "vi-du-thieu-tot": '[[image_prompt.examples]]\nmo_ta = "a"\ntom_tat = "b"\n',
    "vi-du-tot-co-so": (
        '[[image_prompt.examples]]\nmo_ta = "a"\ntot = "A gate with 2 hinges."\ntom_tat = "b"\n'
    ),
    "vi-du-xau-la-so": (
        '[[image_prompt.examples]]\nmo_ta = "a"\ntot = "A gate."\ntom_tat = "b"\nxau = 3\n'
    ),
}


@pytest.mark.parametrize("body", list(BROKEN_CONFIGS.values()), ids=list(BROKEN_CONFIGS))
def test_broken_section_is_tolerated_with_a_fixed_message(tmp_path, body):
    rules = p.load_image_prompt_rules(_toml(tmp_path, body))
    assert rules.problem == p.MSG_RULES_BROKEN
    assert not rules.examples


def test_good_parts_survive_next_to_broken_ones(tmp_path):
    body = (
        '[image_prompt]\nrules = ["  Viết   ngắn  "]\n'
        '[[image_prompt.examples]]\nmo_ta = "a"\ntot = "A gate."\ntom_tat = "b"\n'
        '[[image_prompt.examples]]\nmo_ta = "a"\ntom_tat = "b"\n'
    )
    rules = p.load_image_prompt_rules(_toml(tmp_path, body))
    assert rules.rules == ("Viết ngắn",)
    assert rules.examples == (PromptExample(description="a", good="A gate.", summary="b"),)
    assert rules.problem == p.MSG_RULES_BROKEN


@pytest.mark.parametrize("kind", ["khong-co-file", "sai-cu-phap", "khong-phai-utf8"])
def test_unreadable_file_never_raises(tmp_path, kind):
    path = tmp_path / "content.toml"
    if kind == "sai-cu-phap":
        path.write_text("[image_prompt\nrules = [", encoding="utf-8")
    elif kind == "khong-phai-utf8":
        path.write_bytes(b"[image_prompt]\nrules = ['\xff\xfe']\n")
    rules = p.load_image_prompt_rules(path)
    assert rules.problem == p.MSG_RULES_UNREADABLE
    assert rules.rules == () and rules.examples == ()


def test_problem_messages_never_copy_file_text(tmp_path):
    marker = "CHU-RIENG-CUA-FILE"
    rules = p.load_image_prompt_rules(_toml(tmp_path, f'image_prompt = "{marker}"\n'))
    assert marker not in rules.problem


# ----------------------------------------------------------------- lời dặn hệ thống


def test_fixed_part_comes_first_and_stays_without_config():
    system = p.image_text_system(ImagePromptRules(), AltRules())
    assert system.startswith(p.IMAGE_TEXT_SYSTEM)
    assert p.FRAME_RULE in system and p.ALT_PRIVATE_RULE in system
    assert p.PROMPT_RULES_HEADER not in system and p.PROMPT_EXAMPLES_HEADER not in system


def test_config_rules_only_add_after_the_fixed_part():
    rules = p.load_image_prompt_rules()
    system = p.image_text_system(rules, AltRules(rules=("Alt ngắn gọn",)))
    fixed_end = system.index(p.ALT_PRIVATE_RULE) + len(p.ALT_PRIVATE_RULE)
    assert system.index(p.PROMPT_RULES_HEADER) > fixed_end
    assert system.index(p.PROMPT_EXAMPLES_HEADER) > fixed_end
    assert "- Alt ngắn gọn" in system
    for example in rules.examples:
        assert f"- Ví dụ xấu: «{example.bad}». {example.why}" in system


def test_bad_example_without_reason_is_not_sent():
    rules = ImagePromptRules(
        examples=(PromptExample(description="a", good="A gate.", summary="b", bad="BAD-XAU"),)
    )
    system = p.image_text_system(rules, AltRules())
    assert "BAD-XAU" not in system and "Nên viết: «A gate.»" in system


def test_too_long_config_part_is_dropped_whole_fixed_part_kept():
    rules = ImagePromptRules(rules=("x" * (p.RULES_LIMIT + 1),))
    system = p.image_text_system(rules, AltRules())
    assert p.PROMPT_RULES_HEADER not in system
    assert system.startswith(p.IMAGE_TEXT_SYSTEM) and p.ALT_PRIVATE_RULE in system


def test_protection_stays_when_the_section_is_removed(tmp_path):
    """LC-T153-1: không có mục [image_prompt] thì kiểu ảnh, mệnh đề, đuôi, bộ kiểm vẫn áp."""
    empty = p.load_image_prompt_rules(_toml(tmp_path, ""))
    assert empty == ImagePromptRules()
    system = p.image_text_system(empty, AltRules())
    assert system.startswith(p.IMAGE_TEXT_SYSTEM)
    prompt = p.compose_prompt(spec())
    assert prompt.startswith(f"{p.IMAGE_STYLE} {p.IMAGE_SAFETY_LEAD} ")
    assert prompt.endswith(p.IMAGE_SAFETY_TAIL)
    with pytest.raises(PromptError):
        p.compose_prompt(spec(subject="a gate with a logo"))


def test_module_never_imports_streamlit_or_writes_approval():
    source = (ROOT / "seo_app" / "images" / "prompt.py").read_text(encoding="utf-8")
    assert "import streamlit" not in source and "from streamlit" not in source
    assert "alt_approved" not in source and "approved_sha256" not in source
