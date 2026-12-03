"""Tự chọn ảnh trong thư mục cho các chỗ cần ảnh của cả bài (phiếu T-143).

Thiết kế T-140 mục 1.1–1.7, T-141 mục 1.7; chủ dự án chốt 18/11 (ảnh có trong thư mục thì app tự
chọn, không hỏi) và câu 4A của T-140 (không giới hạn số ảnh thật mỗi bài, chỉ lấy khi khớp rõ).

Cách chọn:

- Mặt thẻ của mỗi chỗ rút từ chữ bằng ``tags.text_facets`` (chỉ giá trị của danh sách cố định):
  vật, vật liệu, việc lấy từ mô tả chỗ ảnh; mô tả không có thì từ tiêu đề mục, rồi từ từ khóa của
  bài. Giai đoạn từ mô tả (rồi tiêu đề mục). Khu vực: khu vực của bài, không có thì khu vực nêu
  trong từ khóa, mô tả, tiêu đề mục.
- Chấm điểm (``score``): mỗi vật trùng đúng +6, mỗi vật cùng họ (một bên chung hơn: «cửa» – «cửa
  kéo») +3; vật liệu trùng +2, khác hẳn (hai bên đều có, không trùng, không cùng họ) −2; việc trùng
  (kể cả cùng họ: «sơn» – «sơn lại») +1; khu vực trùng khu vực của bài +2; giai đoạn trùng +2,
  ngược −2.
- Đủ hợp khi có vật trùng đúng, hoặc tổng ≥ 5 **và** có vật cùng họ. Không có vật nào trùng hay
  cùng họ thì không bao giờ tự chọn (khu vực, giai đoạn không đủ).
- Hòa điểm: ảnh chưa dùng ở bài khác (sổ ảnh đã gửi, ``seo_app.storage.image_usage``) → giai đoạn
  hợp → ảnh sửa gần nhất → thứ tự ``ImageRef``. «Giai đoạn hợp» khi mô tả không nói tình trạng là
  ảnh ``sau`` trước, ảnh không rõ giai đoạn, rồi ảnh ``truoc`` (khuyến nghị Lá Chắn LC-T140-12:
  ảnh «trước khi sửa» hay lộ mặt tiền nhà khách nhất).
- Gán tham lam theo thứ tự chỗ trong bài. Một ảnh không dùng hai lần trong bài; bản sao (cùng tên,
  cỡ, giờ sửa: ``ImageFingerprint``) tính là một ảnh. Chỗ đã có quyết định (bạn chọn tay, «Để trống
  chỗ này») không bao giờ bị đè, và ảnh bạn đã chọn tay không được tự chọn cho chỗ khác.

An toàn (điều kiện Lá Chắn LC-T140-11, LC-T140-12 bản sửa theo T-141, LC-T141-4):

- **Chỉ đọc tên**: chỉ ``ImageLibrary.list_folder`` (tên và ``stat``), trang ≤ 200 ảnh, tối đa
  ``MAX_FOLDERS`` thư mục, ``MAX_IMAGES`` ảnh mỗi lần; không ``read_image_bytes``, không
  ``stat_image``, không mở file ảnh nào (Google Drive không phải tải ảnh về). Thẻ bằng
  ``ImageTagStore.resolve_many`` theo từng trang.
- Luôn đi từ thư mục gốc xuống (``roots()`` → thư mục con tầng đầu → quét cả cây thư mục đã chọn),
  không bao giờ ``list_folder`` từ đường dẫn lấy trong nháp (LC-T055-1): ``ImageSlot.chosen`` chỉ
  dùng để so.
- Không gửi ảnh hay chữ nào cho AI, không gọi mạng. Kết quả chỉ là ảnh của lần quét này kèm thẻ đã
  kiểm (``ImageTags``) và mã lý do cố định; **không bao giờ** ghi duyệt: ``SlotPick.draft_image``
  luôn cho ``alt_approved=False``, không ``approved_sha256``.
- Ảnh có dấu hiệu ảnh AI (tên thư mục, tên file, thư mục gốc ``ai_roots``) vẫn là ảnh AI
  (``source="ai"``, không mã công trình, khu vực, giai đoạn).
"""

from __future__ import annotations

import math
import time
import unicodedata
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass

from seo_app.images.folders import (
    MAX_PAGE_SIZE,
    ImageEntry,
    ImageFolderError,
    ImageLibrary,
    ImageRef,
    SubFolder,
)
from seo_app.images.tags import (
    PHASE_AFTER,
    PHASE_BEFORE,
    SOURCE_AI,
    ImageTags,
    TextFacets,
    is_ai_name,
    match_area,
    tags_for_folder,
    text_facets,
)
from seo_app.storage.drafts import DraftImage
from seo_app.storage.image_tags import ImageTagStore
from seo_app.text import remove_accents

MAX_FOLDERS = 5  # số thư mục con (tầng đầu của các thư mục gốc) được quét cả cây
MAX_IMAGES = 1000  # số ảnh tối đa xét mỗi lần tự chọn
PAGE_SIZE = MAX_PAGE_SIZE  # 200 ảnh mỗi trang ``list_folder``, cũng là cỡ mỗi lần ``resolve_many``
DEFAULT_MAX_SECONDS = 30.0  # tổng thời gian quét; mỗi lần ``list_folder`` còn giới hạn riêng

SCORE_OBJECT_EXACT = 6
SCORE_OBJECT_FAMILY = 3
SCORE_MATERIAL_SAME = 2
SCORE_MATERIAL_OTHER = -2
SCORE_ACTION = 1
SCORE_AREA = 2
SCORE_PHASE_SAME = 2
SCORE_PHASE_OPPOSITE = -2
MIN_FAMILY_SCORE = 5  # chỉ có vật cùng họ thì tổng phải từ mức này

# Mã lý do cố định khi một chỗ không được tự chọn ảnh; trang đổi mã thành câu ``REASON_LABELS``.
REASON_DECIDED = "decided"
REASON_NO_FOLDERS = "no_folders"
REASON_NO_SUBJECT = "no_subject"
REASON_NO_MATCH = "no_match"
REASON_SCAN_LIMIT = "scan_limit"
REASON_LABELS = {
    REASON_DECIDED: (
        "Chỗ này đã có lựa chọn của bạn (chọn tay hay «Để trống chỗ này»): app không đổi."
    ),
    REASON_NO_FOLDERS: "Chưa có thư mục ảnh dùng được trên máy này nên app chưa tìm ảnh thư mục.",
    REASON_NO_SUBJECT: (
        "Mô tả chỗ ảnh không nêu vật nào trong danh sách hạng mục (cổng, cửa kéo, bản lề…) nên app "
        "không tự chọn ảnh thư mục."
    ),
    REASON_NO_MATCH: "Không có ảnh nào trong thư mục khớp rõ với chỗ này.",
    REASON_SCAN_LIMIT: (
        "Thư mục ảnh quá nhiều nên app mới xem một phần và chưa thấy ảnh khớp. Bạn có thể chọn tay."
    ),
}
REASONS = tuple(REASON_LABELS)


@dataclass(frozen=True)
class ImageFingerprint:
    """Dấu vân tay một ảnh: tên file chữ thường (dạng NFC), cỡ byte, giờ sửa làm tròn giây. Không
    đọc nội dung file. Hai bản sao cùng tên, cỡ, giờ sửa là một ảnh; ảnh dời thư mục trên cùng máy
    vẫn nhận ra."""

    name: str
    size: int
    modified: int

    @classmethod
    def of(cls, entry: ImageEntry) -> ImageFingerprint:
        if not isinstance(entry, ImageEntry):
            raise TypeError("Dấu vân tay chỉ lấy từ ImageEntry của lần quét thư mục ảnh.")
        return cls(
            name=unicodedata.normalize("NFC", entry.name).casefold(),
            size=entry.size,
            modified=math.floor(entry.modified + 0.5),
        )


@dataclass(frozen=True)
class ImageSlot:
    """Một chỗ cần ảnh của bài.

    - ``slot_id``: mã chỗ (trang dùng ``img-<id>``), chỉ để trả lại trong kết quả.
    - ``description``: mô tả ảnh trong dàn ý (nguồn chính); ``heading``: tiêu đề mục.
    - ``decided``: chỗ đã có quyết định (bạn chọn tay, «Để trống chỗ này»): không bao giờ bị đè.
    - ``chosen``: ảnh thư mục bạn đã chọn tay cho chỗ này (có thì chỗ này cũng là ``decided``).
      Chỉ dùng để không tự chọn lại ảnh đó cho chỗ khác; không bao giờ được quét hay mở.
    """

    slot_id: str
    description: str = ""
    heading: str = ""
    decided: bool = False
    chosen: ImageRef | None = None

    def __post_init__(self) -> None:
        if type(self.slot_id) is not str:
            raise TypeError("Mã chỗ ảnh phải là chữ.")
        if self.chosen is not None and not isinstance(self.chosen, ImageRef):
            raise TypeError("Ảnh đã chọn tay phải là ImageRef.")

    @property
    def is_decided(self) -> bool:
        """Có quyết định (giá trị lạ của ``decided`` cũng tính là có: không bao giờ đè nhầm)."""
        return bool(self.decided) or self.chosen is not None


@dataclass(frozen=True)
class SlotFacets:
    """Mặt thẻ dùng để chấm một chỗ (đã gộp mô tả, tiêu đề mục, từ khóa, khu vực của bài)."""

    objects: tuple[str, ...] = ()
    materials: tuple[str, ...] = ()
    actions: tuple[str, ...] = ()
    area: str = ""
    phase: str = ""


@dataclass(frozen=True)
class Match:
    """Kết quả chấm một ảnh (hay một thư mục) cho một chỗ."""

    score: int
    exact: int  # số vật trùng đúng
    family: int  # số vật cùng họ (không trùng đúng)
    unrelated: bool  # bên ảnh có vật mà không vật nào trùng hay cùng họ

    @property
    def qualifies(self) -> bool:
        """Đủ hợp để tự chọn: có vật trùng đúng, hoặc tổng ≥ 5 và có vật cùng họ."""
        return self.exact > 0 or (self.family > 0 and self.score >= MIN_FAMILY_SCORE)


@dataclass(frozen=True)
class Candidate:
    """Một ảnh của lần quét, kèm thẻ đang dùng (thẻ sửa tay hay thẻ đọc từ tên thư mục)."""

    entry: ImageEntry
    tags: ImageTags
    fingerprint: ImageFingerprint
    facets: TextFacets


@dataclass(frozen=True)
class SlotPick:
    """Kết quả một chỗ: ảnh được chọn (``entry``, ``tags``), hay mã lý do (``reason``)."""

    slot_id: str
    entry: ImageEntry | None = None
    tags: ImageTags | None = None
    score: int = 0
    used_elsewhere: bool = False  # ảnh đã gửi ở bài khác (chỉ khi không còn ảnh nào tốt hơn)
    reason: str = ""

    @property
    def picked(self) -> bool:
        return self.entry is not None

    def draft_image(self) -> DraftImage:
        """Ảnh để lưu vào nháp: alt rỗng, **chưa duyệt** (LC-T141-4, LC-T140-12). Người dùng duyệt
        ở bước cuối; hàm này không bao giờ ghi ``alt_approved`` hay ``approved_sha256``."""
        if self.entry is None or self.tags is None:
            raise ValueError("Chỗ này không có ảnh tự chọn.")
        return DraftImage.from_library(self.entry, self.tags)


@dataclass(frozen=True)
class AutoPickResult:
    """Kết quả tự chọn cho cả bài, đúng thứ tự các chỗ đưa vào."""

    picks: tuple[SlotPick, ...]
    folders_scanned: int = 0
    images_seen: int = 0
    complete: bool = True  # đã quét hết phần được phép (không chạm ngân sách, không lỗi đọc)

    @property
    def picked_count(self) -> int:
        return sum(pick.picked for pick in self.picks)


# ------------------------------------------------------------------ mặt thẻ, chấm điểm


def _family(a: str, b: str) -> bool:
    """Hai giá trị cùng họ: một bên chung hơn, các chữ của nó là phần đầu của bên kia («cửa» –
    «cửa kéo», «sắt» – «sắt mạ kẽm», «sơn» – «sơn lại»). «lá cửa», «song cửa» không cùng họ
    «cửa»."""
    left = remove_accents(a).casefold().split()
    right = remove_accents(b).casefold().split()
    if len(left) == len(right):
        return False
    short, long = (left, right) if len(left) < len(right) else (right, left)
    return long[: len(short)] == short


def _related(a: str, b: str) -> bool:
    return a == b or _family(a, b)


def slot_facets(slot: ImageSlot, *, keyword: str = "", area: str = "") -> SlotFacets:
    """Mặt thẻ của một chỗ: vật, vật liệu, việc từ mô tả; thiếu thì từ tiêu đề mục, rồi từ khóa.
    Giai đoạn từ mô tả, rồi tiêu đề mục. Khu vực: ``area`` của bài (phải khớp danh sách), không có
    thì khu vực đầu tiên nêu trong từ khóa, mô tả, tiêu đề mục."""
    sources = [text_facets(slot.description), text_facets(slot.heading), text_facets(keyword)]

    def first(name: str, among: Sequence[TextFacets] = sources) -> tuple[str, ...]:
        for facets in among:
            values = getattr(facets, name)
            if values:
                return values
        return ()

    phase = sources[0].phase or sources[1].phase
    article_area = match_area(area) if isinstance(area, str) and area.strip() else ""
    if not article_area:
        areas = first("areas", (sources[2], sources[0], sources[1]))
        article_area = areas[0] if areas else ""
    return SlotFacets(
        objects=first("objects"),
        materials=first("materials"),
        actions=first("actions"),
        area=article_area,
        phase=phase,
    )


def score(slot: SlotFacets, image: TextFacets, tags: ImageTags) -> Match:
    """Chấm ``tags`` (thẻ ảnh hay thẻ thư mục; ``image``: mặt thẻ của hạng mục) cho một chỗ."""
    exact = sum(1 for obj in slot.objects if obj in image.objects)
    family = sum(
        1
        for obj in slot.objects
        if obj not in image.objects and any(_family(obj, other) for other in image.objects)
    )
    total = SCORE_OBJECT_EXACT * exact + SCORE_OBJECT_FAMILY * family
    if slot.materials and image.materials:
        if set(slot.materials) & set(image.materials):
            total += SCORE_MATERIAL_SAME
        elif not any(_related(a, b) for a in slot.materials for b in image.materials):
            total += SCORE_MATERIAL_OTHER
    if any(_related(a, b) for a in slot.actions for b in image.actions):
        total += SCORE_ACTION
    if slot.area and tags.area == slot.area:
        total += SCORE_AREA
    if slot.phase and tags.phase:
        total += SCORE_PHASE_SAME if tags.phase == slot.phase else SCORE_PHASE_OPPOSITE
    unrelated = bool(image.objects) and exact == 0 and family == 0
    return Match(score=total, exact=exact, family=family, unrelated=unrelated)


def _phase_rank(slot_phase: str, image_phase: str) -> int:
    """0 hợp nhất. Mô tả không nói tình trạng: ảnh ``sau`` trước, ảnh ``truoc`` sau cùng."""
    if slot_phase:
        if image_phase == slot_phase:
            return 0
        return 1 if not image_phase else 2
    return {PHASE_AFTER: 0, "": 1, PHASE_BEFORE: 2}.get(image_phase, 1)


def _ref_key(ref: ImageRef) -> tuple[int, str]:
    """So ``ImageRef`` không phân biệt hoa thường, cùng dạng Unicode (như kho thẻ ảnh)."""
    return ref.root_index, unicodedata.normalize("NFC", ref.rel_path).casefold()


# ------------------------------------------------------------------ quét


@dataclass
class _Scan:
    library: ImageLibrary
    tag_store: ImageTagStore
    ai_roots: frozenset[int]
    deadline: float
    clock: Callable[[], float]
    max_folders: int
    max_images: int
    complete: bool = True
    folders_scanned: int = 0

    def time_is_up(self) -> bool:
        if self.clock() > self.deadline:
            self.complete = False
            return True
        return False

    def folders(self, wanted: Sequence[SlotFacets]) -> list[tuple[int, SubFolder]]:
        """Tối đa ``max_folders`` thư mục con tầng đầu điểm cao nhất của mọi thư mục gốc. Bỏ thư
        mục có vật khác hẳn mọi chỗ; thư mục chưa ghi vật (tên chung, năm…) xếp sau."""
        ranked: list[tuple[tuple, int, SubFolder]] = []
        for root in self.library.roots():
            if not root.available or self.time_is_up():
                continue
            try:
                listing = self.library.list_folder(
                    root.index, "", recursive=False, page_size=PAGE_SIZE
                )
            except ImageFolderError:
                self.complete = False
                continue
            if listing.truncated:
                self.complete = False
            for sub in listing.subfolders:
                try:
                    tags = tags_for_folder(sub).tags
                except ImageFolderError:
                    continue
                if root.index in self.ai_roots:
                    tags = _as_ai(tags)
                facets = text_facets(tags.category)
                matches = [score(slot, facets, tags) for slot in wanted]
                if all(match.unrelated for match in matches):
                    continue
                related = any(match.exact or match.family for match in matches)
                best = max(match.score for match in matches)
                key = (not related, -best, root.index, sub.name.casefold(), sub.name)
                ranked.append((key, root.index, sub))
        ranked.sort(key=lambda row: row[0])
        if len(ranked) > self.max_folders:
            self.complete = False
        return [(root_index, sub) for _key, root_index, sub in ranked[: self.max_folders]]

    def candidates(self, folders: Iterable[tuple[int, SubFolder]]) -> list[Candidate]:
        """Ảnh trong cả cây các thư mục đã chọn, từng trang ≤ 200, tối đa ``max_images`` ảnh."""
        found: dict[tuple[int, str], Candidate] = {}
        for root_index, sub in folders:
            page = 1
            while True:
                if len(found) >= self.max_images:  # còn trang hay thư mục chưa xem
                    self.complete = False
                    return list(found.values())
                if self.time_is_up():
                    return list(found.values())
                try:
                    listing = self.library.list_folder(
                        root_index, sub.rel_path, recursive=True, page=page, page_size=PAGE_SIZE
                    )
                except ImageFolderError:
                    self.complete = False
                    break
                if page == 1:
                    self.folders_scanned += 1
                if listing.truncated:
                    self.complete = False
                entries = [entry for entry in listing.images if _ref_key(entry.ref) not in found]
                room = self.max_images - len(found)
                if len(entries) > room:
                    self.complete = False
                    entries = entries[:room]
                resolved = self.tag_store.resolve_many([entry.ref for entry in entries])
                for entry in entries:
                    tags = resolved[entry.ref].tags
                    if root_index in self.ai_roots:
                        tags = _as_ai(tags)
                    found[_ref_key(entry.ref)] = Candidate(
                        entry=entry,
                        tags=tags,
                        fingerprint=ImageFingerprint.of(entry),
                        facets=text_facets(tags.category),
                    )
                if listing.page >= listing.page_count:
                    break
                page += 1
        return list(found.values())


def _as_ai(tags: ImageTags) -> ImageTags:
    """Ảnh trong thư mục gốc ảnh AI: ảnh AI, chỉ giữ hạng mục (như kho thẻ ảnh ``_keep_ai``)."""
    return tags if tags.is_ai else ImageTags(source=SOURCE_AI, category=tags.category)


# ------------------------------------------------------------------ gán ảnh cho cả bài


def pick_images(
    slots: Sequence[ImageSlot],
    *,
    library: ImageLibrary,
    tag_store: ImageTagStore,
    keyword: str = "",
    area: str = "",
    used: Collection[ImageFingerprint] = frozenset(),
    ai_roots: Collection[int] = frozenset(),
    max_folders: int = MAX_FOLDERS,
    max_images: int = MAX_IMAGES,
    max_seconds: float = DEFAULT_MAX_SECONDS,
    clock: Callable[[], float] = time.monotonic,
) -> AutoPickResult:
    """Gán ảnh trong thư mục cho các chỗ cần ảnh của cả bài (xem đầu module).

    - ``keyword``: từ khóa chính của bài; ``area``: khu vực của bài (dòng kế hoạch), không có thì
      để trống.
    - ``used``: dấu vân tay ảnh đã gửi ở bài khác (``ImageUsageStore.used_fingerprints()``), chỉ để
      xếp ảnh chưa dùng lên trước khi hòa điểm.
    - ``ai_roots``: số thứ tự các thư mục gốc là thư mục ảnh AI (trang tính bằng đường dẫn khai báo,
      ``write.ai_root_indexes``); tên gốc có dấu hiệu ảnh AI cũng tự nhận.

    Trả kết quả từng chỗ theo đúng thứ tự ``slots``. Không ném lỗi đọc thư mục: thư mục không đọc
    được thì bỏ qua và ghi ``complete=False``. Không ghi gì vào ổ, nháp hay kho.
    """
    slots = list(slots)
    if not all(isinstance(slot, ImageSlot) for slot in slots):
        raise TypeError("pick_images chỉ nhận danh sách ImageSlot.")
    facets = [slot_facets(slot, keyword=keyword, area=area) for slot in slots]
    open_slots = [
        index for index, slot in enumerate(slots) if not slot.is_decided and facets[index].objects
    ]
    available = [root for root in library.roots() if root.available]
    ai_root_set = {index for index in ai_roots if type(index) is int}
    ai_root_set.update(root.index for root in available if is_ai_name(root.label))

    candidates: list[Candidate] = []
    scan = _Scan(
        library=library,
        tag_store=tag_store,
        ai_roots=frozenset(ai_root_set),
        deadline=clock() + max_seconds,
        clock=clock,
        max_folders=max(1, min(max_folders, MAX_FOLDERS)),
        max_images=max(1, min(max_images, MAX_IMAGES)),
    )
    if open_slots and available:
        folders = scan.folders([facets[index] for index in open_slots])
        candidates = scan.candidates(folders)

    # Ảnh bạn đã chọn tay (và bản sao của nó) coi như đã dùng trong bài ngay từ đầu.
    chosen_refs = {_ref_key(slot.chosen) for slot in slots if slot.chosen is not None}
    taken = {item.fingerprint for item in candidates if _ref_key(item.entry.ref) in chosen_refs}
    used_set = frozenset(used)
    picks: list[SlotPick] = []
    for index, slot in enumerate(slots):
        wanted = facets[index]
        if slot.is_decided:
            picks.append(SlotPick(slot.slot_id, reason=REASON_DECIDED))
            continue
        if not wanted.objects:
            picks.append(SlotPick(slot.slot_id, reason=REASON_NO_SUBJECT))
            continue
        if not available:
            picks.append(SlotPick(slot.slot_id, reason=REASON_NO_FOLDERS))
            continue
        best: tuple[tuple, Candidate, Match] | None = None
        for item in candidates:
            if item.fingerprint in taken:
                continue
            match = score(wanted, item.facets, item.tags)
            if not match.qualifies:
                continue
            key = (
                -match.score,
                item.fingerprint in used_set,
                _phase_rank(wanted.phase, item.tags.phase),
                -item.entry.modified,
                item.entry.ref.root_index,
                item.entry.ref.rel_path,
            )
            if best is None or key < best[0]:
                best = (key, item, match)
        if best is None:
            reason = REASON_NO_MATCH if scan.complete else REASON_SCAN_LIMIT
            picks.append(SlotPick(slot.slot_id, reason=reason))
            continue
        _key, item, match = best
        taken.add(item.fingerprint)
        picks.append(
            SlotPick(
                slot.slot_id,
                entry=item.entry,
                tags=item.tags,
                score=match.score,
                used_elsewhere=item.fingerprint in used_set,
            )
        )
    return AutoPickResult(
        picks=tuple(picks),
        folders_scanned=scan.folders_scanned,
        images_seen=len(candidates),
        complete=scan.complete,
    )


__all__ = [
    "DEFAULT_MAX_SECONDS",
    "MAX_FOLDERS",
    "MAX_IMAGES",
    "PAGE_SIZE",
    "REASONS",
    "REASON_DECIDED",
    "REASON_LABELS",
    "REASON_NO_FOLDERS",
    "REASON_NO_MATCH",
    "REASON_NO_SUBJECT",
    "REASON_SCAN_LIMIT",
    "AutoPickResult",
    "Candidate",
    "ImageFingerprint",
    "ImageSlot",
    "Match",
    "SlotFacets",
    "SlotPick",
    "pick_images",
    "score",
    "slot_facets",
]
