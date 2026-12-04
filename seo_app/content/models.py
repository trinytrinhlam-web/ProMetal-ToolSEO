"""Khuôn dữ liệu AI phải trả về ở từng bước viết bài (đã kiểm tra trước khi dùng)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Competitor(BaseModel):
    title: str = Field(description="Tiêu đề bài đứng đầu Google")
    url: str = Field(description="Đường dẫn bài đó, chép đúng từ kết quả tìm kiếm")
    covers: str = Field(description="Bài đó đã nói được gì, một câu")
    missing: str = Field(description="Bài đó còn thiếu gì người đọc cần, một câu")


class Research(BaseModel):
    intent: list[str] = Field(description="2-4 câu: người tìm là ai, muốn biết/làm gì")
    article_type: str = Field(description="Dạng bài hợp nhất, ví dụ: so sánh có bảng, hướng dẫn")
    competitors: list[Competitor]
    new_angles: list[str] = Field(description="2-4 điều bài mình phải có mà đối thủ thiếu")
    questions: list[str] = Field(description="Câu hỏi người tìm hay thắc mắc thêm")


class OutlineItem(BaseModel):
    heading: str = Field(description="Tiêu đề mục (H2)")
    points: list[str] = Field(description="Các ý chính sẽ viết trong mục")
    image: str = Field(description="Ảnh nên đặt ở mục này để làm gì; để trống nếu không cần")


class Outline(BaseModel):
    title: str = Field(description="Tiêu đề bài (H1)")
    items: list[OutlineItem]


class Section(BaseModel):
    heading: str
    body: str = Field(description="Nội dung mục, định dạng Markdown, không lặp lại tiêu đề")


class Draft(BaseModel):
    title: str
    intro: str = Field(description="Đoạn mở bài, Markdown")
    sections: list[Section] = Field(description="Đúng thứ tự và tiêu đề như dàn ý")


class Gap(BaseModel):
    """Một chỗ viết chung vì thiếu chất liệu thật, ở chế độ tự động (T-141 1.4, T-144).

    Mô tả trường dùng cùng chữ với lời dặn viết của Ngòi Bút (LC-T144-5): AI đọc cả hai. Mã kiểm
    trước khi dùng (``seo_app.content.workflow.clean_gaps``); chỉ hiện ở bước duyệt, không bao giờ
    vào bài hay lên website."""

    section: int = Field(description="Số phần: 0 = mở bài, 1 = mục thứ nhất, …")
    sentence: str = Field(
        description="Câu viết chung, chép NGUYÊN VĂN từ bài (đúng từng ký tự, kể cả dấu ** nếu có)"
    )
    need: str = Field(description="Cần bổ sung gì, một câu ngắn, dưới 150 ký tự")


class AutoDraft(Draft):
    """Bài viết ở chế độ tự động: như ``Draft``, thêm ``gaps``.

    ``gaps`` bắt buộc, không có giá trị mặc định: khuôn «strict» của OpenAI đòi đủ mọi trường.
    ``Draft`` của đường soạn tay không đổi."""

    gaps: list[Gap] = Field(
        description="Các chỗ viết chung vì thiếu chất liệu thật, tối đa 10; không có thì để trống"
    )


# Khuôn prompt ảnh minh họa (T-141 1.10, T-153). Các thành phần chọn trong danh sách là chữ tiếng
# Anh do Ngòi Bút viết (T-153) và Lá Chắn duyệt: AI chỉ chọn, không viết chữ tự do (LC-T141-18).
ImagePosition = Literal[
    "Foreground left",
    "Foreground center",
    "Foreground right",
    "Midground left",
    "Midground center",
    "Midground right",
    "Background left",
    "Background center",
    "Background right",
]
ImagePeople = Literal["Empty scene", "Only gloved hands in view", "A distant figure, back turned"]
ImageAngle = Literal["Eye-level", "Low-angle", "High-angle", "Top-down"]
ImageShot = Literal["close-up", "medium shot", "wide shot"]
ImageLens = Literal["wide-angle lens", "standard lens", "short telephoto lens", "macro lens"]
ImageLighting = Literal[
    "soft daylight",
    "overcast daylight",
    "warm afternoon sun",
    "workshop lighting",
    "warm indoor lighting",
]
ImageComposition = Literal[
    "subject centered", "rule of thirds", "softly blurred background", "symmetrical framing"
]


class ImageDetail(BaseModel):
    """Thành phần 5: một chi tiết phụ và vị trí của nó trong khung ảnh."""

    position: ImagePosition = Field(description="Vị trí trong khung, chọn trong danh sách")
    detail: str = Field(description="Chi tiết phụ, tiếng Anh, dưới 35 ký tự")


class ImagePromptSpec(BaseModel):
    """Prompt ảnh AI theo từng thành phần (T-141 1.10). Mã kiểm từng trường rồi ghép
    (``seo_app.images.prompt.compose_prompt``); trần ký tự nằm trong mã, không nằm trong khuôn: một
    trường dài quá chỉ làm trống chỗ ảnh đó, không làm hỏng cả lần gọi."""

    subject: str = Field(description="Thành phần 2 · vật chính, tiếng Anh, dưới 70 ký tự")
    material: str = Field(description="Thành phần 3 · cỡ, chất liệu, màu, dưới 50 ký tự")
    condition: str = Field(
        description="Thành phần 4 · tình trạng hư hay thao tác đang làm, dưới 70 ký tự"
    )
    details: list[ImageDetail] = Field(description="Thành phần 5 · chi tiết phụ, tối đa 3")
    people: ImagePeople = Field(description="Thành phần 6 · người, chọn trong danh sách")
    setting: str = Field(description="Thành phần 7 · bối cảnh, nền, dưới 50 ký tự")
    angle: ImageAngle = Field(description="Thành phần 8 · góc máy, chọn trong danh sách")
    shot: ImageShot = Field(description="Thành phần 8 · cỡ cảnh, chọn trong danh sách")
    lens: ImageLens = Field(description="Thành phần 9 · ống kính, chọn trong danh sách")
    lighting: ImageLighting = Field(description="Thành phần 10 · ánh sáng, chọn trong danh sách")
    composition: ImageComposition = Field(
        description="Thành phần 11 · bố cục, chọn trong danh sách"
    )
    colors: str = Field(description="Thành phần 12 · màu chủ đạo, hai hay ba màu, dưới 25 ký tự")


class ImageText(BaseModel):
    """Chữ cho một chỗ ảnh. Chỗ ảnh thật: ``prompt`` là ``null``, ``summary_vi`` rỗng."""

    slot: int = Field(description="Số chỗ ảnh, đúng số ghi ở khung dữ liệu của chỗ đó")
    prompt: ImagePromptSpec | None = Field(
        description="Chỗ ảnh AI: prompt tiếng Anh theo từng thành phần; chỗ ảnh thật: null"
    )
    summary_vi: str = Field(
        description="Chỗ ảnh AI: một câu tiếng Việt dưới 120 ký tự tả ảnh sẽ tạo; ảnh thật: rỗng"
    )
    alt_vi: str = Field(description="Alt tiếng Việt")
    caption_vi: str = Field(description="Chú thích tiếng Việt; chuỗi rỗng nếu không cần")


class ImageTexts(BaseModel):
    """Chữ cho mọi chỗ ảnh của bài, một lần gọi AI (T-141 1.7, LC-T141-19)."""

    items: list[ImageText] = Field(description="Đúng một mục cho mỗi chỗ ảnh")


class SectionText(BaseModel):
    body: str = Field(description="Nội dung mới của mục, Markdown, không lặp lại tiêu đề")


class Flag(BaseModel):
    section: int = Field(description="Số thứ tự phần: 0 = mở bài, 1 = mục thứ nhất, …")
    sentence: str = Field(description="Câu có vấn đề, chép NGUYÊN VĂN từ bài")
    reason: str = Field(description="Vì sao cần sửa, ngắn gọn")
    replacement: str = Field(description="Câu thay thế; để trống nếu nên bỏ hẳn câu này")


class Scores(BaseModel):
    friendly: int = Field(description="Thân thiện, 0-100")
    natural: int = Field(description="Tự nhiên, không máy móc, 0-100")
    readable: int = Field(description="Dễ đọc, 0-100")
    specific: int = Field(description="Cụ thể, có ích, 0-100")
    seo: int = Field(description="Chuẩn SEO, 0-100")


class Review(BaseModel):
    scores: Scores
    flags: list[Flag]
    summary: str = Field(description="Nhận xét chung một câu")


class PlanSuggestion(BaseModel):
    """Một đề xuất thay đổi kế hoạch AI trả về (T-098). Code kiểm từng mục (``seo_app.plan.propose
    .from_ai``), mục sai bị bỏ. Không có trường slug, trang đích, địa chỉ web: AI không đưa được
    địa chỉ nào vào kế hoạch (LC-T094-20). Mọi trường là chữ (kể cả ngày) để một mục viết sai
    không làm hỏng cả câu trả lời; trường không đổi là chuỗi rỗng. Không đặt giá trị mặc định
    (như các khuôn AI khác): khuôn «strict» của OpenAI đòi đủ mọi trường."""

    action: str = Field(description='"them" (bài mới), "cap_nhat" (sửa bài có sẵn) hoặc "bo"')
    key: str = Field(
        description="Mã bài có sẵn trong kế hoạch hiện tại (bắt buộc khi cap_nhat, bo); "
        "chuỗi rỗng khi them"
    )
    keyword: str = Field(description="Từ khóa chính (bắt buộc khi them); rỗng nếu không đổi")
    secondary: str = Field(description="Từ khóa phụ, ý cần có; rỗng nếu không đổi")
    intent: str = Field(description="Ý định; rỗng nếu không đổi")
    kind: str = Field(description="Loại trang; rỗng nếu không đổi")
    priority: str = Field(description="Cao, Trung bình hoặc Thấp; rỗng nếu không đổi")
    planned_date: str = Field(description="Ngày dự kiến dd/mm/yyyy; rỗng nếu không đổi")
    planned_time: str = Field(description="Giờ đăng HH:MM; rỗng nếu không đổi")
    title_hint: str = Field(description="Tiêu đề dự kiến; rỗng nếu không đổi")
    notes: str = Field(description="Ghi chú; rỗng nếu không đổi")
    reason: str = Field(description="Lý do ngắn, một câu, bằng lời của người dùng đọc được")


class PlanSuggestions(BaseModel):
    """Khuôn AI trả về khi đọc kế hoạch dạng chữ tự do (T-098)."""

    items: list[PlanSuggestion] = Field(description="Các thay đổi đề xuất, tối đa 100 mục")


SCORE_LABELS = {
    "friendly": "Thân thiện",
    "natural": "Tự nhiên, không máy móc",
    "readable": "Dễ đọc",
    "specific": "Cụ thể, có ích",
    "seo": "Chuẩn SEO",
}
