import math
import random
import threading
import tkinter as tk
import time
from dataclasses import dataclass
from bisect import bisect_left, bisect_right
from typing import Dict, List, Optional, Tuple

import customtkinter as ctk


EPSILON = 1e-9

TRANSLATIONS = {
    "ko": {
        "app_title": "TerrafirmaCraft 합금 계산기",
        "material_input": "재료 입력",
        "material_name": "재료 이름",
        "owned_count": "소지 개수",
        "mb_per_item": "아이템 당 mB",
        "min_ratio": "최소 비율",
        "max_ratio": "최대 비율",
        "color": "색상",
        "alloy_target": "합금 목표",
        "alloy_target_name": "합금 목표 이름",
        "target_count": "목표 제작 개수",
        "mb_per_ingot": "주괴 당 mB",
        "crucible_capacity": "Crucible 최대 mB",
        "vessel": "Vessel",
        "crucible": "Crucible",
        "calculate": "계산",
        "fill_all_fields": "모든 입력 필드를 채워주세요.",
        "need_material": "재료를 최소 1개 이상 입력해야 합니다.",
        "calculating": "계산 중...",
        "input_error": "입력 오류",
        "error": "오류가 발생했습니다.",
        "no_solution": "제작 가능한 조합이 없습니다.",
        "ready_message": "재료와 합금 목표를 입력한 뒤 계산 버튼을 누르세요.",
        "possible": "제작 가능 여부",
        "possible_yes": "가능",
        "possible_no": "불가능",
        "alloy_name": "합금 목표 이름",
        "target_ingots": "목표 제작 주괴 개수",
        "actual_ingots": "실제 제작 가능한 주괴 개수",
        "total_mb": "총 투입 mB",
        "target_mb": "필요한 목표 mB",
        "leftover_mb": "남는 mB",
        "elapsed": "계산 시간",
        "material_mb_ratio": "재료별 투입 mB / 비율",
        "items_to_use": "투입해야 하는 아이템 이름과 개수",
        "input_row": "입력 행",
        "count_suffix": "개",
        "constraints": "제약 조건",
        "capacity_passed": "{mode} 용량 제한 통과: {total} / {capacity} mB",
        "search_limit": "계산 탐색 상한: {capacity} mB",
        "vessel_slots_passed": "Vessel 아이템 슬롯 제한 통과: {slots} / 4",
        "crucible_no_slot_limit": "Crucible은 아이템 종류 개수 제한 없음",
        "single_material_ratio_ignored": "단일 재료 입력: 비율 조건 무시",
        "best_found": "제작 가능한 최적 조합을 찾았습니다.",
        "language_button": "EN",
        "int_required": "{label}에는 정수를 입력해야 합니다.",
        "number_required": "{label}에는 숫자를 입력해야 합니다.",
        "positive_required": "{label}은 0보다 커야 합니다.",
        "non_negative_required": "{name}: 소지 개수는 0 이상이어야 합니다.",
        "mb_positive_required": "{name}: 아이템 당 mB는 0보다 커야 합니다.",
        "min_ratio_non_negative": "{name}: 최소 비율은 0 이상이어야 합니다.",
        "max_ratio_limit": "{name}: 최대 비율은 100 이하여야 합니다.",
        "ratio_order": "{name}: 최소 비율은 최대 비율보다 클 수 없습니다.",
        "ratio_conflict": "{name}: 같은 재료명의 비율 조건들이 서로 충돌합니다.",
        "min_sum_over": "모든 재료의 최소 비율 합이 100을 초과합니다.",
        "max_sum_under": "모든 재료의 최대 비율 합이 100보다 작습니다.",
        "target_over_capacity": "목표 mB({target})가 {mode} 용량({capacity} mB)보다 큽니다.",
    },
    "en": {
        "app_title": "TerrafirmaCraft Alloy Calculator",
        "material_input": "Material Input",
        "material_name": "Material Name",
        "owned_count": "Owned Count",
        "mb_per_item": "mB per Item",
        "min_ratio": "Min Ratio",
        "max_ratio": "Max Ratio",
        "color": "Color",
        "alloy_target": "Alloy Target",
        "alloy_target_name": "Alloy Target Name",
        "target_count": "Target Craft Count",
        "mb_per_ingot": "mB per Ingot",
        "crucible_capacity": "Crucible Max mB",
        "vessel": "Vessel",
        "crucible": "Crucible",
        "calculate": "Calculate",
        "fill_all_fields": "Please fill in all input fields.",
        "need_material": "Please enter at least one material.",
        "calculating": "Calculating...",
        "input_error": "Input Error",
        "error": "An error occurred.",
        "no_solution": "No valid combination found.",
        "ready_message": "Enter materials and an alloy target, then press Calculate.",
        "possible": "Craftable",
        "possible_yes": "Yes",
        "possible_no": "No",
        "alloy_name": "Alloy Target Name",
        "target_ingots": "Target Ingot Count",
        "actual_ingots": "Actual Craftable Ingot Count",
        "total_mb": "Total Input mB",
        "target_mb": "Required Target mB",
        "leftover_mb": "Leftover mB",
        "elapsed": "Calculation Time",
        "material_mb_ratio": "Material Input mB / Ratio",
        "items_to_use": "Items and Counts to Use",
        "input_row": "Input Row",
        "count_suffix": "items",
        "constraints": "Constraints",
        "capacity_passed": "{mode} capacity passed: {total} / {capacity} mB",
        "search_limit": "Search limit: {capacity} mB",
        "vessel_slots_passed": "Vessel slot limit passed: {slots} / 4",
        "crucible_no_slot_limit": "Crucible has no item type slot limit",
        "single_material_ratio_ignored": "Single material input: ratio constraints ignored",
        "best_found": "Found the best craftable combination.",
        "language_button": "한",
        "int_required": "{label} must be an integer.",
        "number_required": "{label} must be a number.",
        "positive_required": "{label} must be greater than 0.",
        "non_negative_required": "{name}: owned count must be 0 or greater.",
        "mb_positive_required": "{name}: mB per item must be greater than 0.",
        "min_ratio_non_negative": "{name}: min ratio must be 0 or greater.",
        "max_ratio_limit": "{name}: max ratio must be 100 or less.",
        "ratio_order": "{name}: min ratio cannot be greater than max ratio.",
        "ratio_conflict": "{name}: ratio constraints for the same material conflict.",
        "min_sum_over": "The sum of minimum material ratios is greater than 100.",
        "max_sum_under": "The sum of maximum material ratios is less than 100.",
        "target_over_capacity": "Target mB ({target}) is larger than {mode} capacity ({capacity} mB).",
    },
}

COLOR_TOOLTIP_TEXTS = {
    "ko": """사용 가능한 색상:

빨강 (red)
파랑 (blue)
초록 (green)
노랑 (yellow)
주황 (orange)
보라 (purple)
검정 (black)
흰색 (white)
회색 (gray)
갈색 (brown)""",
    "en": """Available colors:

red
blue
green
yellow
orange
purple
black
white
gray
brown""",
}

KOREAN_COLORS = {
    "빨강": "red",
    "붉은색": "red",
    "파랑": "blue",
    "초록": "green",
    "녹색": "green",
    "노랑": "yellow",
    "주황": "orange",
    "보라": "purple",
    "검정": "black",
    "흰색": "white",
    "하양": "white",
    "회색": "gray",
    "갈색": "brown",
}


@dataclass(frozen=True)
class MaterialRowData:
    row_id: int
    name: str
    owned: int
    mb_per_item: int
    min_ratio: float
    max_ratio: float
    color: str


@dataclass
class Candidate:
    mb: int
    item_count: int
    row_counts: Dict[int, int]
    slot_count: int = 0


@dataclass
class CombinedCandidate:
    item_count: int
    row_counts: Dict[int, int]
    material_mbs: Dict[str, int]
    slot_count: int = 0


@dataclass
class FastAlloyResult:
    possible: bool
    message: str
    total_mb: int = 0
    target_mb: int = 0
    item_count: int = 0
    slot_count: int = 0
    material_mbs: Optional[Dict[str, int]] = None
    row_counts: Optional[Dict[int, int]] = None
    elapsed: float = 0.0
    searched_capacity: int = 0


@dataclass
class CalculationResult:
    possible: bool
    message: str
    alloy_name: str = ""
    target_ingots: int = 0
    actual_ingots: int = 0
    total_mb: int = 0
    target_mb: int = 0
    leftover_mb: int = 0
    material_mbs: Optional[Dict[str, int]] = None
    material_ratios: Optional[Dict[str, float]] = None
    row_counts: Optional[Dict[int, int]] = None
    colors: Optional[Dict[str, str]] = None
    constraint_notes: Optional[List[str]] = None
    elapsed: float = 0.0
    mode: str = ""
    capacity: int = 0
    slot_count: int = 0
    searched_capacity: int = 0
    ratio_ignored: bool = False


class FastAlloyCalculator:
    """Pure calculation engine for bounded alloy candidate search."""

    def calculate(
        self,
        rows: List[MaterialRowData],
        target_mb: int,
        mode: str,
        max_capacity: int,
    ) -> FastAlloyResult:
        started = time.perf_counter()
        if target_mb <= 0:
            raise ValueError("target_mb must be positive")
        if max_capacity <= 0:
            raise ValueError("max_capacity must be positive")
        if target_mb > max_capacity:
            return FastAlloyResult(False, "Target mB is larger than capacity.", target_mb=target_mb)

        grouped_rows, constraints = self._normalize(rows)
        if len(grouped_rows) == 1:
            return self._calculate_single_material(grouped_rows, target_mb, mode, max_capacity, started)
        self._validate_ratio_bounds(constraints)

        search_capacity = self._initial_search_capacity(target_mb, max_capacity)
        max_search_capacity = self._max_search_capacity(target_mb, max_capacity)
        while True:
            result = self._calculate_with_capacity(grouped_rows, constraints, target_mb, mode, search_capacity)
            if result is not None:
                result.elapsed = time.perf_counter() - started
                result.searched_capacity = search_capacity
                return result
            if search_capacity >= max_capacity or search_capacity >= max_search_capacity or max_capacity <= 10000:
                break
            next_capacity = min(max_capacity, max_search_capacity, max(search_capacity * 2, search_capacity + 10000))
            if next_capacity == search_capacity:
                break
            search_capacity = next_capacity

        message = "No valid alloy combination was found."
        if search_capacity < max_capacity:
            message = f"No valid alloy combination was found up to {search_capacity} mB."
        return FastAlloyResult(
            False,
            message,
            target_mb=target_mb,
            elapsed=time.perf_counter() - started,
            searched_capacity=search_capacity,
        )

    def _calculate_single_material(
        self,
        grouped_rows: Dict[str, List[MaterialRowData]],
        target_mb: int,
        mode: str,
        max_capacity: int,
        started: float,
    ) -> FastAlloyResult:
        material_name, material_rows = next(iter(grouped_rows.items()))
        candidates = self.generate_group_candidates(material_rows, max_capacity, mode)
        valid_candidates = [candidate for candidate in candidates if target_mb <= candidate.mb <= max_capacity]
        if not valid_candidates:
            return FastAlloyResult(
                False,
                "No valid alloy combination was found.",
                target_mb=target_mb,
                elapsed=time.perf_counter() - started,
                searched_capacity=max_capacity,
            )

        best = min(valid_candidates, key=lambda candidate: (candidate.mb - target_mb, candidate.item_count, candidate.mb))
        return FastAlloyResult(
            possible=True,
            message="Found optimal single-material combination.",
            total_mb=best.mb,
            target_mb=target_mb,
            item_count=best.item_count,
            slot_count=best.slot_count,
            material_mbs={material_name: best.mb},
            row_counts=best.row_counts,
            elapsed=time.perf_counter() - started,
            searched_capacity=max_capacity,
        )

    def generate_group_candidates(
        self,
        rows: List[MaterialRowData],
        max_capacity: int,
        mode: str = "Crucible",
    ) -> List[Candidate]:
        dp: Dict[int, Candidate] = {0: Candidate(mb=0, item_count=0, row_counts={}, slot_count=0)}

        for row in rows:
            next_dp = dict(dp)
            max_count = min(row.owned, max_capacity // row.mb_per_item)
            if mode == "Vessel":
                max_count = min(max_count, 64)

            for existing_mb, cand in dp.items():
                for count in range(1, max_count + 1):
                    new_mb = existing_mb + row.mb_per_item * count
                    if new_mb > max_capacity:
                        break
                    row_slots = math.ceil(count / 16)
                    new_slot_count = cand.slot_count + row_slots
                    if mode == "Vessel" and new_slot_count > 4:
                        continue

                    new_row_counts = dict(cand.row_counts)
                    new_row_counts[row.row_id] = count
                    new_candidate = Candidate(
                        mb=new_mb,
                        item_count=cand.item_count + count,
                        row_counts=new_row_counts,
                        slot_count=new_slot_count,
                    )
                    old = next_dp.get(new_mb)
                    if old is None or self._candidate_better(new_candidate, old):
                        next_dp[new_mb] = new_candidate
            dp = next_dp

        return sorted(dp.values(), key=lambda cand: (cand.mb, cand.item_count, cand.slot_count))

    def _calculate_with_capacity(
        self,
        grouped_rows: Dict[str, List[MaterialRowData]],
        constraints: Dict[str, Tuple[float, float]],
        target_mb: int,
        mode: str,
        capacity: int,
    ) -> Optional[FastAlloyResult]:
        groups = []
        for material_name, material_rows in grouped_rows.items():
            candidates = self.generate_group_candidates(material_rows, capacity, mode)
            if constraints[material_name][0] > EPSILON:
                candidates = [candidate for candidate in candidates if candidate.mb > 0]
            candidates = [candidate for candidate in candidates if candidate.mb <= capacity]
            if not candidates:
                return None
            groups.append((material_name, constraints[material_name], candidates, [candidate.mb for candidate in candidates]))

        groups.sort(key=lambda group: len(group[2]))

        for total_mb in range(target_mb, capacity + 1):
            state = self._solve_for_total(groups, total_mb, mode)
            if state is None:
                continue
            return FastAlloyResult(
                possible=True,
                message="Found optimal alloy combination.",
                total_mb=total_mb,
                target_mb=target_mb,
                item_count=state.item_count,
                slot_count=state.slot_count,
                material_mbs=state.material_mbs,
                row_counts=state.row_counts,
            )
        return None

    def _solve_for_total(
        self,
        groups: List[Tuple[str, Tuple[float, float], List[Candidate], List[int]]],
        total_mb: int,
        mode: str,
    ) -> Optional[CombinedCandidate]:
        states: Dict[int, CombinedCandidate] = {
            0: CombinedCandidate(item_count=0, row_counts={}, material_mbs={}, slot_count=0)
        }

        for material_name, (min_ratio, max_ratio), candidates, candidate_mbs in groups:
            low_mb = math.ceil((total_mb * min_ratio / 100) - EPSILON)
            high_mb = math.floor((total_mb * max_ratio / 100) + EPSILON)
            left = bisect_left(candidate_mbs, low_mb)
            right = bisect_right(candidate_mbs, high_mb)
            valid_candidates = candidates[left:right]
            if not valid_candidates:
                return None

            next_states: Dict[int, CombinedCandidate] = {}
            for current_mb, state in states.items():
                remaining_mb = total_mb - current_mb
                for candidate in valid_candidates:
                    if candidate.mb > remaining_mb:
                        break
                    new_total = current_mb + candidate.mb
                    new_slot_count = state.slot_count + candidate.slot_count
                    if mode == "Vessel" and new_slot_count > 4:
                        continue
                    new_state = CombinedCandidate(
                        item_count=state.item_count + candidate.item_count,
                        row_counts={**state.row_counts, **candidate.row_counts},
                        material_mbs={**state.material_mbs, material_name: candidate.mb},
                        slot_count=new_slot_count,
                    )
                    old = next_states.get(new_total)
                    if old is None or self._combined_better(new_state, old):
                        next_states[new_total] = new_state
            if not next_states:
                return None
            states = next_states

        state = states.get(total_mb)
        if state is None:
            return None
        if mode == "Vessel" and not self._vessel_counts_valid(state.row_counts):
            return None
        return state

    def _normalize(
        self,
        rows: List[MaterialRowData],
    ) -> Tuple[Dict[str, List[MaterialRowData]], Dict[str, Tuple[float, float]]]:
        grouped_rows: Dict[str, List[MaterialRowData]] = {}
        constraints: Dict[str, Tuple[float, float]] = {}
        for row in rows:
            grouped_rows.setdefault(row.name, []).append(row)
            current_min, current_max = constraints.get(row.name, (0.0, 100.0))
            constraints[row.name] = (max(current_min, row.min_ratio), min(current_max, row.max_ratio))

        if len(grouped_rows) >= 2:
            for name, (min_ratio, max_ratio) in constraints.items():
                if min_ratio > max_ratio:
                    raise ValueError(f"{name}: conflicting ratio constraints for the same material.")
        return grouped_rows, constraints

    def _validate_ratio_bounds(self, constraints: Dict[str, Tuple[float, float]]):
        min_sum = sum(value[0] for value in constraints.values())
        max_sum = sum(value[1] for value in constraints.values())
        if min_sum > 100 + EPSILON:
            raise ValueError("The sum of minimum material ratios is greater than 100.")
        if max_sum < 100 - EPSILON:
            raise ValueError("The sum of maximum material ratios is less than 100.")

    def _initial_search_capacity(self, target_mb: int, max_capacity: int) -> int:
        if max_capacity <= 10000:
            return max_capacity
        return min(max_capacity, max(10000, target_mb * 2, target_mb + 5000))

    def _max_search_capacity(self, target_mb: int, max_capacity: int) -> int:
        if max_capacity <= 10000:
            return max_capacity
        return min(max_capacity, max(100000, target_mb * 4, target_mb + 50000))

    def _candidate_better(self, candidate: Candidate, old: Candidate) -> bool:
        return (candidate.item_count, candidate.slot_count) < (old.item_count, old.slot_count)

    def _combined_better(self, candidate: CombinedCandidate, old: CombinedCandidate) -> bool:
        return (candidate.item_count, candidate.slot_count) < (old.item_count, old.slot_count)

    def _vessel_counts_valid(self, row_counts: Dict[int, int]) -> bool:
        if any(count >= 65 for count in row_counts.values()):
            return False
        slot_count = sum(math.ceil(count / 16) for count in row_counts.values() if count > 0)
        return slot_count <= 4


class Tooltip:
    _active_tooltip = None

    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show)
        self.widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if Tooltip._active_tooltip is not None and Tooltip._active_tooltip is not self:
            Tooltip._active_tooltip.hide()
        self.hide()
        if self.tip_window is not None:
            return

        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tip_window = tk.Toplevel(self.widget)
        self.tip_window.wm_overrideredirect(True)
        self.tip_window.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            self.tip_window,
            text=self.text,
            justify="left",
            background="#222222",
            foreground="white",
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=6,
        )
        label.pack()
        Tooltip._active_tooltip = self

    def hide(self, event=None):
        if self.tip_window is not None:
            self.tip_window.destroy()
            self.tip_window = None
        if Tooltip._active_tooltip is self:
            Tooltip._active_tooltip = None


class MaterialInputRow:
    FIELD_KEYS = ("material_name", "owned_count", "mb_per_item", "min_ratio", "max_ratio", "color")

    def __init__(self, parent, row_id: int, translate, language: str):
        self.row_id = row_id
        self.translate = translate
        self.language = language
        self.frame = ctk.CTkFrame(parent)
        self.frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        self.name_entry = self._entry("material_name", 0, 150)
        self.owned_entry = self._entry("owned_count", 1, 80)
        self.mb_entry = self._entry("mb_per_item", 2, 90)
        self.min_entry = self._entry("min_ratio", 3, 80)
        self.max_entry = self._entry("max_ratio", 4, 80)
        self.color_entry = self._entry("color", 5, 100)
        self.tooltip = Tooltip(self.color_entry, COLOR_TOOLTIP_TEXTS[self.language])

    def _entry(self, key: str, column: int, width: int):
        entry = ctk.CTkEntry(self.frame, width=width, placeholder_text=self.translate(key))
        entry.grid(row=0, column=column, padx=4, pady=4, sticky="ew")
        return entry

    def grid(self, row: int):
        self.frame.grid(row=row, column=0, padx=6, pady=3, sticky="ew")

    def destroy(self):
        self.tooltip.hide()
        self.frame.destroy()

    def update_language(self, language: str):
        self.language = language
        for entry, key in zip(self.entries(), self.FIELD_KEYS):
            entry.configure(placeholder_text=self.translate(key))
        self.tooltip.text = COLOR_TOOLTIP_TEXTS[self.language]

    def entries(self):
        return [
            self.name_entry,
            self.owned_entry,
            self.mb_entry,
            self.min_entry,
            self.max_entry,
            self.color_entry,
        ]

    def has_empty_field(self, ignore_ratio: bool = False) -> bool:
        required_entries = [self.name_entry, self.owned_entry, self.mb_entry, self.color_entry]
        if not ignore_ratio:
            required_entries.extend([self.min_entry, self.max_entry])
        return any(entry.get().strip() == "" for entry in required_entries)

    def read(self, ignore_ratio: bool = False) -> MaterialRowData:
        name = self.name_entry.get().strip()
        owned = self._read_int(self.owned_entry, self.translate("owned_count"))
        mb_per_item = self._read_int(self.mb_entry, self.translate("mb_per_item"))

        if ignore_ratio:
            min_ratio = 0.0
            max_ratio = 100.0
        else:
            min_ratio = self._read_float(self.min_entry, self.translate("min_ratio"))
            max_ratio = self._read_float(self.max_entry, self.translate("max_ratio"))

        if owned < 0:
            raise ValueError(self.translate("non_negative_required", name=name))
        if mb_per_item <= 0:
            raise ValueError(self.translate("mb_positive_required", name=name))
        if not ignore_ratio:
            if min_ratio < 0:
                raise ValueError(self.translate("min_ratio_non_negative", name=name))
            if max_ratio > 100:
                raise ValueError(self.translate("max_ratio_limit", name=name))
            if min_ratio > max_ratio:
                raise ValueError(self.translate("ratio_order", name=name))

        return MaterialRowData(
            row_id=self.row_id,
            name=name,
            owned=owned,
            mb_per_item=mb_per_item,
            min_ratio=min_ratio,
            max_ratio=max_ratio,
            color=self.color_entry.get().strip(),
        )

    def _read_int(self, entry, label: str) -> int:
        value = entry.get().strip()
        try:
            return int(value)
        except ValueError as exc:
            raise ValueError(self.translate("int_required", label=label)) from exc

    def _read_float(self, entry, label: str) -> float:
        value = entry.get().strip()
        try:
            return float(value)
        except ValueError as exc:
            raise ValueError(self.translate("number_required", label=label)) from exc


class AlloyCalculator:
    def __init__(self, translate=None):
        self.fast_calculator = FastAlloyCalculator()
        self.translate = translate or (lambda key, **kwargs: TRANSLATIONS["ko"][key].format(**kwargs))

    def _t(self, key: str, **kwargs) -> str:
        return self.translate(key, **kwargs)

    def calculate(
        self,
        rows: List[MaterialRowData],
        alloy_name: str,
        target_ingots: int,
        mb_per_ingot: int,
        mode: str,
        crucible_capacity: Optional[int],
    ) -> CalculationResult:
        started = time.perf_counter()
        target_mb = target_ingots * mb_per_ingot
        capacity = 3024 if mode == "Vessel" else int(crucible_capacity or 0)

        unique_material_count = len({row.name for row in rows})
        use_ratio = unique_material_count >= 2

        constraints, colors = self._group_constraints(rows)
        if use_ratio:
            self._validate_ratio_bounds(constraints)

        fast_result = self.fast_calculator.calculate(rows, target_mb, mode, capacity)
        elapsed = time.perf_counter() - started
        if not fast_result.possible:
            return CalculationResult(False, self._t("no_solution"), target_mb=target_mb, elapsed=elapsed)

        total_mb = fast_result.total_mb
        material_mbs = fast_result.material_mbs or {}
        material_ratios = {
            material: (mb / total_mb * 100 if total_mb else 0.0)
            for material, mb in material_mbs.items()
            if mb > 0
        }

        notes = [self._t("capacity_passed", mode=mode, total=total_mb, capacity=capacity)]
        if fast_result.searched_capacity and fast_result.searched_capacity < capacity:
            notes.append(self._t("search_limit", capacity=fast_result.searched_capacity))
        if mode == "Vessel":
            notes.append(self._t("vessel_slots_passed", slots=fast_result.slot_count))
        else:
            notes.append(self._t("crucible_no_slot_limit"))
        if not use_ratio:
            notes.append(self._t("single_material_ratio_ignored"))

        return CalculationResult(
            possible=True,
            message=self._t("best_found"),
            alloy_name=alloy_name,
            target_ingots=target_ingots,
            actual_ingots=total_mb // mb_per_ingot,
            total_mb=total_mb,
            target_mb=target_mb,
            leftover_mb=total_mb - target_mb,
            material_mbs=material_mbs,
            material_ratios=material_ratios,
            row_counts=fast_result.row_counts or {},
            colors=colors,
            constraint_notes=notes,
            elapsed=elapsed,
            mode=mode,
            capacity=capacity,
            slot_count=fast_result.slot_count,
            searched_capacity=fast_result.searched_capacity,
            ratio_ignored=not use_ratio,
        )

    def _group_constraints(self, rows: List[MaterialRowData]) -> Tuple[Dict[str, Tuple[float, float]], Dict[str, str]]:
        constraints: Dict[str, Tuple[float, float]] = {}
        colors: Dict[str, str] = {}
        for row in rows:
            current_min, current_max = constraints.get(row.name, (0.0, 100.0))
            constraints[row.name] = (max(current_min, row.min_ratio), min(current_max, row.max_ratio))
            colors.setdefault(row.name, normalize_color(row.color))

        for name, (min_ratio, max_ratio) in constraints.items():
            if min_ratio > max_ratio:
                raise ValueError(self._t("ratio_conflict", name=name))
        return constraints, colors

    def _validate_ratio_bounds(self, constraints: Dict[str, Tuple[float, float]]):
        min_sum = sum(value[0] for value in constraints.values())
        max_sum = sum(value[1] for value in constraints.values())
        if min_sum > 100 + EPSILON:
            raise ValueError(self._t("min_sum_over"))
        if max_sum < 100 - EPSILON:
            raise ValueError(self._t("max_sum_under"))


def normalize_color(value: str) -> str:
    color = value.strip().lower()
    color = KOREAN_COLORS.get(color, color)
    if color:
        try:
            from matplotlib.colors import is_color_like

            if is_color_like(color):
                return color
        except Exception:
            if color.startswith("#") and len(color) in (4, 7):
                return color
    return "#{:06x}".format(random.randint(0x222222, 0xEEEEEE))


class AlloyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.language = "ko"
        self.geometry("1200x900")
        self.minsize(800, 600)

        self.rows: List[MaterialInputRow] = []
        self.next_row_id = 1
        self.calculator = AlloyCalculator(self.t)
        self.canvas: Optional[object] = None
        self.translated_widgets: List[Tuple[object, str]] = []
        self.entry_labels: List[Tuple[object, str, object]] = []
        self.header_labels: List[Tuple[object, str]] = []
        self.current_result: Optional[CalculationResult] = None
        self.current_result_rows: List[MaterialRowData] = []
        self.current_mb_per_ingot = 0

        self._build_layout()
        self._apply_language()

    def t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.language][key]
        return text.format(**kwargs) if kwargs else text

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=3)
        self.grid_rowconfigure(1, weight=2)

        self.material_panel = ctk.CTkFrame(self)
        self.material_panel.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="nsew")
        self.material_panel.grid_columnconfigure(0, weight=1)
        self.material_panel.grid_rowconfigure(2, weight=1)

        top_bar = ctk.CTkFrame(self.material_panel)
        top_bar.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        self.material_title_label = ctk.CTkLabel(top_bar, font=ctk.CTkFont(size=18, weight="bold"))
        self.material_title_label.pack(side="left", padx=8)
        self.translated_widgets.append((self.material_title_label, "material_input"))
        ctk.CTkButton(top_bar, text="+", width=42, command=self.add_material_row).pack(side="right", padx=4)
        ctk.CTkButton(top_bar, text="-", width=42, command=self.remove_material_row).pack(side="right", padx=4)

        header = ctk.CTkFrame(self.material_panel)
        header.grid(row=1, column=0, padx=8, sticky="ew")
        for col, key in enumerate(MaterialInputRow.FIELD_KEYS):
            header.grid_columnconfigure(col, weight=1)
            label = ctk.CTkLabel(header)
            label.grid(row=0, column=col, padx=4, pady=4, sticky="ew")
            self.header_labels.append((label, key))

        self.material_scroll = ctk.CTkScrollableFrame(self.material_panel)
        self.material_scroll.grid(row=2, column=0, padx=8, pady=(4, 8), sticky="nsew")
        self.material_scroll.grid_columnconfigure(0, weight=1)

        self.target_panel = ctk.CTkFrame(self)
        self.target_panel.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")
        self._build_target_panel()

        self.result_panel = ctk.CTkFrame(self)
        self.result_panel.grid(row=0, column=1, rowspan=2, padx=(5, 10), pady=10, sticky="nsew")
        self.result_panel.grid_columnconfigure(0, weight=1)
        self.result_panel.grid_rowconfigure(1, weight=1)
        self._build_result_panel()

    def _build_target_panel(self):
        self.target_panel.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.target_title_label = ctk.CTkLabel(self.target_panel, font=ctk.CTkFont(size=18, weight="bold"))
        self.target_title_label.grid(row=0, column=0, columnspan=4, padx=12, pady=(12, 8), sticky="w")
        self.translated_widgets.append((self.target_title_label, "alloy_target"))

        self.alloy_name_entry = self._labeled_entry(self.target_panel, "alloy_target_name", 1, 0)
        self.target_count_entry = self._labeled_entry(self.target_panel, "target_count", 1, 1)
        self.ingot_mb_entry = self._labeled_entry(self.target_panel, "mb_per_ingot", 1, 2)
        self.crucible_capacity_entry = self._labeled_entry(self.target_panel, "crucible_capacity", 1, 3)

        self.mode_var = ctk.StringVar(value="Vessel")
        self.vessel_radio = ctk.CTkRadioButton(self.target_panel, text="Vessel", variable=self.mode_var, value="Vessel", command=self._sync_mode)
        self.vessel_radio.grid(row=3, column=0, padx=12, pady=10, sticky="w")
        self.translated_widgets.append((self.vessel_radio, "vessel"))
        self.crucible_radio = ctk.CTkRadioButton(self.target_panel, text="Crucible", variable=self.mode_var, value="Crucible", command=self._sync_mode)
        self.crucible_radio.grid(row=3, column=1, padx=12, pady=10, sticky="w")
        self.translated_widgets.append((self.crucible_radio, "crucible"))
        self._sync_mode()

    def _build_result_panel(self):
        self.calculate_button = ctk.CTkButton(self.result_panel, height=42, command=self.calculate)
        self.calculate_button.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.translated_widgets.append((self.calculate_button, "calculate"))
        self.result_text = ctk.CTkTextbox(self.result_panel, wrap="word")
        self.result_text.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        self.chart_frame = ctk.CTkFrame(self.result_panel)
        self.chart_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        self.chart_frame.grid_columnconfigure(0, weight=1)
        self.chart_frame.grid_rowconfigure(0, weight=1)
        self.language_toggle_button = ctk.CTkButton(self.result_panel, width=56, command=self.toggle_language)
        self.language_toggle_button.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="e")

    def _labeled_entry(self, parent, key: str, row: int, column: int):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=row, column=column, padx=10, pady=8, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        label = ctk.CTkLabel(frame)
        label.grid(row=0, column=0, padx=8, pady=(6, 2), sticky="w")
        entry = ctk.CTkEntry(frame)
        entry.grid(row=1, column=0, padx=8, pady=(2, 8), sticky="ew")
        self.entry_labels.append((label, key, entry))
        return entry

    def add_material_row(self):
        row = MaterialInputRow(self.material_scroll, self.next_row_id, self.t, self.language)
        self.next_row_id += 1
        self.rows.append(row)
        row.grid(len(self.rows) - 1)

    def remove_material_row(self):
        if self.rows:
            self.rows.pop().destroy()

    def toggle_language(self):
        self.language = "en" if self.language == "ko" else "ko"
        self._apply_language()

    def _apply_language(self):
        self.title(self.t("app_title"))
        for widget, key in self.translated_widgets:
            widget.configure(text=self.t(key))
        for label, key in self.header_labels:
            label.configure(text=self.t(key))
        for label, key, entry in self.entry_labels:
            label.configure(text=self.t(key))
            entry.configure(placeholder_text=self.t(key))
        for row in self.rows:
            row.update_language(self.language)
        self.language_toggle_button.configure(text=self.t("language_button"))
        if self.current_result is not None:
            self._display_result(self.current_result, self.current_result_rows, self.current_mb_per_ingot)
        else:
            self._write_result(self.t("ready_message"))

    def _sync_mode(self):
        if self.mode_var.get() == "Vessel":
            self.crucible_capacity_entry.configure(state="disabled")
        else:
            self.crucible_capacity_entry.configure(state="normal")

    def calculate(self):
        try:
            input_data = self._collect_input_data()
        except ValueError as exc:
            self.current_result = None
            self._write_result(f"{self.t('input_error')}\n\n{exc}")
            self._clear_chart()
            return
        except Exception as exc:
            self.current_result = None
            self._write_result(f"{self.t('error')}\n\n{exc}")
            self._clear_chart()
            return

        self.calculate_button.configure(state="disabled")
        self._clear_chart()
        self.current_result = None
        self._write_result(self.t("calculating") + "\n")

        thread = threading.Thread(target=self._calculate_worker, args=(input_data,), daemon=True)
        thread.start()

    def _collect_input_data(self):
        self._validate_before_parsing()

        use_ratio = self._use_ratio_inputs()
        ignore_ratio = not use_ratio
        rows = [row.read(ignore_ratio=ignore_ratio) for row in self.rows]
        alloy_name = self.alloy_name_entry.get().strip()
        target_ingots = self._read_positive_int(self.target_count_entry, self.t("target_count"))
        mb_per_ingot = self._read_positive_int(self.ingot_mb_entry, self.t("mb_per_ingot"))
        mode = self.mode_var.get()
        crucible_capacity = None
        if mode == "Crucible":
            crucible_capacity = self._read_positive_int(self.crucible_capacity_entry, self.t("crucible_capacity"))

        if use_ratio:
            constraints, _ = self.calculator._group_constraints(rows)
            self.calculator._validate_ratio_bounds(constraints)

        capacity = 3024 if mode == "Vessel" else int(crucible_capacity or 0)
        target_mb = target_ingots * mb_per_ingot
        if target_mb > capacity:
            raise ValueError(self.t("target_over_capacity", target=target_mb, mode=mode, capacity=capacity))

        return rows, alloy_name, target_ingots, mb_per_ingot, mode, crucible_capacity

    def _calculate_worker(self, input_data):
        rows, alloy_name, target_ingots, mb_per_ingot, mode, crucible_capacity = input_data
        try:
            result = self.calculator.calculate(rows, alloy_name, target_ingots, mb_per_ingot, mode, crucible_capacity)
            self.after(0, lambda: self._display_result(result, rows, mb_per_ingot))
        except Exception as exc:
            message = str(exc)
            self.after(0, lambda: self._show_calculation_error(message))
        finally:
            self.after(0, lambda: self.calculate_button.configure(state="normal"))

    def _show_calculation_error(self, message: str):
        self.current_result = None
        self._write_result(f"{self.t('error')}\n\n{message}")
        self._clear_chart()

    def _validate_before_parsing(self):
        if len(self.rows) < 1:
            raise ValueError(self.t("need_material"))

        ignore_ratio = not self._use_ratio_inputs()
        if any(row.has_empty_field(ignore_ratio=ignore_ratio) for row in self.rows):
            raise ValueError(self.t("fill_all_fields"))

        target_entries = [self.alloy_name_entry, self.target_count_entry, self.ingot_mb_entry]
        if self.mode_var.get() == "Crucible":
            target_entries.append(self.crucible_capacity_entry)

        if any(entry.get().strip() == "" for entry in target_entries):
            raise ValueError(self.t("fill_all_fields"))

    def _use_ratio_inputs(self) -> bool:
        material_names = {row.name_entry.get().strip() for row in self.rows if row.name_entry.get().strip()}
        return len(material_names) >= 2

    def _read_positive_int(self, entry, label: str) -> int:
        value = entry.get().strip()
        try:
            parsed = int(value)
        except ValueError as exc:
            raise ValueError(self.t("int_required", label=label)) from exc
        if parsed <= 0:
            raise ValueError(self.t("positive_required", label=label))
        return parsed

    def _display_result(self, result: CalculationResult, rows: List[MaterialRowData], mb_per_ingot: int):
        if not result.possible:
            self.current_result = result
            self.current_result_rows = rows
            self.current_mb_per_ingot = mb_per_ingot
            self._write_result(
                f"{self.t('possible')}: {self.t('possible_no')}\n\n{self.t('no_solution')}\n{self.t('elapsed')}: {result.elapsed:.4f}s"
            )
            self._clear_chart()
            return

        self.current_result = result
        self.current_result_rows = rows
        self.current_mb_per_ingot = mb_per_ingot
        row_lookup = {row.row_id: row for row in rows}
        lines = [
            f"{self.t('possible')}: {self.t('possible_yes')}",
            f"{self.t('alloy_name')}: {result.alloy_name}",
            f"{self.t('target_ingots')}: {result.target_ingots}",
            f"{self.t('actual_ingots')}: {result.actual_ingots}",
            f"{self.t('total_mb')}: {result.total_mb}",
            f"{self.t('target_mb')}: {result.target_mb}",
            f"{self.t('leftover_mb')}: {result.leftover_mb}",
            f"{self.t('elapsed')}: {result.elapsed:.4f}s",
            "",
            self.t("material_mb_ratio"),
        ]

        for material, mb in sorted((result.material_mbs or {}).items()):
            if mb <= 0:
                continue
            ratio = (result.material_ratios or {}).get(material, 0.0)
            lines.append(f"- {material}: {mb} mB / {ratio:.6g}%")

        lines.extend(["", self.t("items_to_use")])
        for row_id, count in sorted((result.row_counts or {}).items()):
            row = row_lookup[row_id]
            lines.append(
                f"- {row.name} ({self.t('input_row')} {row_id}, {row.mb_per_item} mB/item): {count} {self.t('count_suffix')}"
            )

        lines.extend(["", self.t("constraints")])
        lines.extend(f"- {note}" for note in self._result_constraint_notes(result))

        self._write_result("\n".join(lines))
        self._draw_chart(result)

    def _result_constraint_notes(self, result: CalculationResult) -> List[str]:
        notes = [
            self.t("capacity_passed", mode=result.mode, total=result.total_mb, capacity=result.capacity)
        ]
        if result.searched_capacity and result.searched_capacity < result.capacity:
            notes.append(self.t("search_limit", capacity=result.searched_capacity))
        if result.mode == "Vessel":
            notes.append(self.t("vessel_slots_passed", slots=result.slot_count))
        else:
            notes.append(self.t("crucible_no_slot_limit"))
        if result.ratio_ignored:
            notes.append(self.t("single_material_ratio_ignored"))
        return notes

    def _write_result(self, text: str):
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", text)
        self.result_text.configure(state="disabled")

    def _clear_chart(self):
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

    def _draw_chart(self, result: CalculationResult):
        self._clear_chart()
        material_mbs = {k: v for k, v in (result.material_mbs or {}).items() if v > 0}
        if not material_mbs:
            return

        import matplotlib

        matplotlib.use("TkAgg")
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from matplotlib.figure import Figure

        labels = list(material_mbs.keys())
        values = list(material_mbs.values())
        colors = [(result.colors or {}).get(label, normalize_color("")) for label in labels]

        figure = Figure(figsize=(4.5, 3.2), dpi=100, facecolor="#2b2b2b")
        axis = figure.add_subplot(111)
        axis.set_facecolor("#2b2b2b")
        axis.pie(values, labels=labels, colors=colors, autopct="%1.1f%%", textprops={"color": "white"})
        axis.axis("equal")

        self.canvas = FigureCanvasTkAgg(figure, master=self.chart_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")


if __name__ == "__main__":
    app = AlloyApp()
    app.mainloop()
