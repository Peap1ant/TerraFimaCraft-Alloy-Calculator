import math
import random
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import customtkinter as ctk


EPSILON = 1e-9

EMPTY_FIELDS_MESSAGE = "모든 입력 필드를 채워주세요."
MIN_MATERIALS_MESSAGE = "재료는 최소 2개 이상 입력해야 합니다."

COLOR_TOOLTIP_TEXT = """사용 가능한 색상:

빨강 (red)
파랑 (blue)
초록 (green)
노랑 (yellow)
주황 (orange)
보라 (purple)
검정 (black)
흰색 (white)
회색 (gray)
갈색 (brown)"""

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
    "하양": "white",
    "흰색": "white",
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
class GroupOption:
    material: str
    total_mb: int
    item_count: int
    slots: int
    row_counts: Dict[int, int]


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


class Tooltip:
    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.window = None
        self.widget.bind("<Enter>", self.show)
        self.widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.window is not None:
            return

        x = self.widget.winfo_pointerx() + 16
        y = self.widget.winfo_pointery() + 16
        self.window = ctk.CTkToplevel(self.widget)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.geometry(f"+{x}+{y}")

        label = ctk.CTkLabel(
            self.window,
            text=self.text,
            justify="left",
            fg_color="#20242a",
            text_color="#f5f5f5",
            corner_radius=6,
            padx=12,
            pady=10,
        )
        label.pack()

    def hide(self, event=None):
        if self.window is not None:
            self.window.destroy()
            self.window = None


class MaterialInputRow:
    def __init__(self, parent, row_id: int):
        self.row_id = row_id
        self.frame = ctk.CTkFrame(parent)
        self.frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        self.name_entry = self._entry("재료 이름", 0, 150)
        self.owned_entry = self._entry("소지 개수", 1, 80)
        self.mb_entry = self._entry("아이템 당 mB", 2, 90)
        self.min_entry = self._entry("최소 비율", 3, 80)
        self.max_entry = self._entry("최대 비율", 4, 80)
        self.color_entry = self._entry("색상", 5, 100)
        self.tooltip = Tooltip(self.color_entry, COLOR_TOOLTIP_TEXT)

    def _entry(self, placeholder: str, column: int, width: int):
        entry = ctk.CTkEntry(self.frame, width=width, placeholder_text=placeholder)
        entry.grid(row=0, column=column, padx=4, pady=4, sticky="ew")
        return entry

    def grid(self, row: int):
        self.frame.grid(row=row, column=0, padx=6, pady=3, sticky="ew")

    def destroy(self):
        self.tooltip.hide()
        self.frame.destroy()

    def entries(self):
        return [
            self.name_entry,
            self.owned_entry,
            self.mb_entry,
            self.min_entry,
            self.max_entry,
            self.color_entry,
        ]

    def has_empty_field(self) -> bool:
        return any(entry.get().strip() == "" for entry in self.entries())

    def read(self) -> MaterialRowData:
        name = self.name_entry.get().strip()
        owned = self._read_int(self.owned_entry, "소지 개수")
        mb_per_item = self._read_int(self.mb_entry, "아이템 당 mB")
        min_ratio = self._read_float(self.min_entry, "최소 비율")
        max_ratio = self._read_float(self.max_entry, "최대 비율")

        if owned < 0:
            raise ValueError(f"{name}: 소지 개수는 0 이상이어야 합니다.")
        if mb_per_item <= 0:
            raise ValueError(f"{name}: 아이템 당 mB는 0보다 커야 합니다.")
        if min_ratio < 0:
            raise ValueError(f"{name}: 최소 비율은 0 이상이어야 합니다.")
        if max_ratio > 100:
            raise ValueError(f"{name}: 최대 비율은 100 이하여야 합니다.")
        if min_ratio > max_ratio:
            raise ValueError(f"{name}: 최소 비율이 최대 비율보다 클 수 없습니다.")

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
            raise ValueError(f"{self.row_id}번 행: {label}에는 정수를 입력해야 합니다.") from exc

    def _read_float(self, entry, label: str) -> float:
        value = entry.get().strip()
        try:
            return float(value)
        except ValueError as exc:
            raise ValueError(f"{self.row_id}번 행: {label}에는 숫자를 입력해야 합니다.") from exc


class AlloyCalculator:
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

        constraints, colors = self._group_constraints(rows)
        self._validate_ratio_bounds(constraints)

        grouped_rows: Dict[str, List[MaterialRowData]] = {}
        for row in rows:
            grouped_rows.setdefault(row.name, []).append(row)

        group_options: List[List[GroupOption]] = []
        for material, material_rows in grouped_rows.items():
            options = self._build_group_options(material, material_rows, capacity, mode)
            if not options:
                return CalculationResult(False, f"{material}: 사용 가능한 후보가 없습니다.")
            group_options.append(options)

        group_options.sort(key=len)
        max_suffix = [0] * (len(group_options) + 1)
        for i in range(len(group_options) - 1, -1, -1):
            max_suffix[i] = max_suffix[i + 1] + max(opt.total_mb for opt in group_options[i])

        best: Optional[Tuple[int, int, int, List[GroupOption]]] = None

        def dfs(index: int, total_mb: int, item_count: int, slots: int, picked: List[GroupOption]):
            nonlocal best

            if total_mb > capacity:
                return
            if mode == "Vessel" and slots > 4:
                return
            if best is not None and total_mb - target_mb > best[0]:
                return
            if total_mb + max_suffix[index] < target_mb:
                return

            if index == len(group_options):
                if total_mb + EPSILON < target_mb:
                    return
                material_mbs = {opt.material: opt.total_mb for opt in picked}
                if not self._ratios_valid(material_mbs, total_mb, constraints):
                    return

                waste = total_mb - target_mb
                candidate = (waste, item_count, slots, list(picked))
                if best is None or candidate[:3] < best[:3]:
                    best = candidate
                return

            for opt in group_options[index]:
                picked.append(opt)
                dfs(index + 1, total_mb + opt.total_mb, item_count + opt.item_count, slots + opt.slots, picked)
                picked.pop()

        dfs(0, 0, 0, 0, [])

        elapsed = time.perf_counter() - started
        if best is None:
            return CalculationResult(
                False,
                "제작 가능한 조합이 없습니다. 비율, 용량, Vessel 슬롯 제한을 확인하세요.",
                elapsed=elapsed,
            )

        _, _, total_slots, picked_options = best
        material_mbs = {opt.material: opt.total_mb for opt in picked_options}
        total_mb = sum(material_mbs.values())
        row_counts: Dict[int, int] = {}
        for opt in picked_options:
            for row_id, count in opt.row_counts.items():
                if count:
                    row_counts[row_id] = count

        material_ratios = {
            material: (mb / total_mb * 100 if total_mb else 0.0)
            for material, mb in material_mbs.items()
            if mb > 0
        }

        notes = [f"{mode} 용량 제한 통과: {total_mb} / {capacity} mB"]
        if mode == "Vessel":
            notes.append(f"Vessel 아이템 종류 슬롯 제한 통과: {total_slots} / 4")
        else:
            notes.append("Crucible은 아이템 종류 개수 제한 없음")

        return CalculationResult(
            possible=True,
            message="제작 가능한 최적 조합을 찾았습니다.",
            alloy_name=alloy_name,
            target_ingots=target_ingots,
            actual_ingots=total_mb // mb_per_ingot,
            total_mb=total_mb,
            target_mb=target_mb,
            leftover_mb=total_mb - target_mb,
            material_mbs=material_mbs,
            material_ratios=material_ratios,
            row_counts=row_counts,
            colors=colors,
            constraint_notes=notes,
            elapsed=elapsed,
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
                raise ValueError(f"{name}: 같은 재료명의 비율 조건들이 서로 충돌합니다.")
        return constraints, colors

    def _validate_ratio_bounds(self, constraints: Dict[str, Tuple[float, float]]):
        min_sum = sum(value[0] for value in constraints.values())
        max_sum = sum(value[1] for value in constraints.values())
        if min_sum > 100 + EPSILON:
            raise ValueError("모든 재료의 최소 비율 합이 100을 초과합니다.")
        if max_sum < 100 - EPSILON:
            raise ValueError("모든 재료의 최대 비율 합이 100보다 작습니다.")

    def _build_group_options(
        self,
        material: str,
        rows: List[MaterialRowData],
        capacity: int,
        mode: str,
    ) -> List[GroupOption]:
        options = [GroupOption(material, 0, 0, 0, {})]

        for row in rows:
            next_options: List[GroupOption] = []
            max_count = min(row.owned, capacity // row.mb_per_item)
            if mode == "Vessel":
                max_count = min(max_count, 64)

            row_choices = []
            for count in range(max_count + 1):
                mb = count * row.mb_per_item
                slots = math.ceil(count / 16) if count else 0
                if mode == "Vessel" and slots > 4:
                    continue
                row_choices.append((count, mb, slots))

            for base in options:
                for count, mb, slots in row_choices:
                    total_mb = base.total_mb + mb
                    total_slots = base.slots + slots
                    if total_mb > capacity:
                        continue
                    if mode == "Vessel" and total_slots > 4:
                        continue
                    counts = dict(base.row_counts)
                    if count:
                        counts[row.row_id] = count
                    next_options.append(
                        GroupOption(material, total_mb, base.item_count + count, total_slots, counts)
                    )
            options = self._trim_options(next_options, mode)

        return sorted(options, key=lambda opt: (opt.total_mb, opt.item_count, opt.slots))

    def _trim_options(self, options: List[GroupOption], mode: str) -> List[GroupOption]:
        best_by_key: Dict[Tuple[int, int], GroupOption] = {}
        for opt in options:
            key = (opt.total_mb, opt.slots if mode == "Vessel" else 0)
            prev = best_by_key.get(key)
            if prev is None or opt.item_count < prev.item_count:
                best_by_key[key] = opt
        return list(best_by_key.values())

    def _ratios_valid(
        self,
        material_mbs: Dict[str, int],
        total_mb: int,
        constraints: Dict[str, Tuple[float, float]],
    ) -> bool:
        if total_mb <= 0:
            return False
        for material, (min_ratio, max_ratio) in constraints.items():
            ratio = material_mbs.get(material, 0) / total_mb * 100
            if ratio + EPSILON < min_ratio or ratio - EPSILON > max_ratio:
                return False
        return True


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

        self.title("TerrafirmaCraft Alloy Calculator")
        self.geometry("1200x900")
        self.minsize(800, 600)

        self.rows: List[MaterialInputRow] = []
        self.next_row_id = 1
        self.calculator = AlloyCalculator()
        self.canvas: Optional[FigureCanvasTkAgg] = None

        self._build_layout()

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
        ctk.CTkLabel(top_bar, text="재료 입력", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=8)
        ctk.CTkButton(top_bar, text="+", width=42, command=self.add_material_row).pack(side="right", padx=4)
        ctk.CTkButton(top_bar, text="-", width=42, command=self.remove_material_row).pack(side="right", padx=4)

        header = ctk.CTkFrame(self.material_panel)
        header.grid(row=1, column=0, padx=8, sticky="ew")
        for col, text in enumerate(("재료 이름", "소지 개수", "아이템 당 mB", "최소 비율", "최대 비율", "색상")):
            header.grid_columnconfigure(col, weight=1)
            ctk.CTkLabel(header, text=text).grid(row=0, column=col, padx=4, pady=4, sticky="ew")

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
        ctk.CTkLabel(self.target_panel, text="합금 목표", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, columnspan=4, padx=12, pady=(12, 8), sticky="w"
        )

        self.alloy_name_entry = self._labeled_entry(self.target_panel, "합금 목표 이름", 1, 0)
        self.target_count_entry = self._labeled_entry(self.target_panel, "목표 제작 개수", 1, 1)
        self.ingot_mb_entry = self._labeled_entry(self.target_panel, "주괴 당 mB", 1, 2)
        self.crucible_capacity_entry = self._labeled_entry(self.target_panel, "Crucible 최대 mB", 1, 3)

        self.mode_var = ctk.StringVar(value="Vessel")
        ctk.CTkRadioButton(self.target_panel, text="Vessel", variable=self.mode_var, value="Vessel", command=self._sync_mode).grid(
            row=3, column=0, padx=12, pady=10, sticky="w"
        )
        ctk.CTkRadioButton(
            self.target_panel, text="Crucible", variable=self.mode_var, value="Crucible", command=self._sync_mode
        ).grid(row=3, column=1, padx=12, pady=10, sticky="w")
        self._sync_mode()

    def _build_result_panel(self):
        ctk.CTkButton(self.result_panel, text="계산", height=42, command=self.calculate).grid(
            row=0, column=0, padx=10, pady=10, sticky="ew"
        )
        self.result_text = ctk.CTkTextbox(self.result_panel, wrap="word")
        self.result_text.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        self.chart_frame = ctk.CTkFrame(self.result_panel)
        self.chart_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        self.chart_frame.grid_columnconfigure(0, weight=1)
        self.chart_frame.grid_rowconfigure(0, weight=1)
        self._write_result("재료와 합금 목표를 입력한 뒤 계산 버튼을 누르세요.")

    def _labeled_entry(self, parent, placeholder: str, row: int, column: int):
        frame = ctk.CTkFrame(parent)
        frame.grid(row=row, column=column, padx=10, pady=8, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(frame, text=placeholder).grid(row=0, column=0, padx=8, pady=(6, 2), sticky="w")
        entry = ctk.CTkEntry(frame, placeholder_text=placeholder)
        entry.grid(row=1, column=0, padx=8, pady=(2, 8), sticky="ew")
        return entry

    def add_material_row(self):
        row = MaterialInputRow(self.material_scroll, self.next_row_id)
        self.next_row_id += 1
        self.rows.append(row)
        row.grid(len(self.rows) - 1)

    def remove_material_row(self):
        if self.rows:
            self.rows.pop().destroy()

    def _sync_mode(self):
        if self.mode_var.get() == "Vessel":
            self.crucible_capacity_entry.configure(state="disabled")
        else:
            self.crucible_capacity_entry.configure(state="normal")

    def calculate(self):
        try:
            self._validate_before_parsing()

            rows = [row.read() for row in self.rows]
            alloy_name = self.alloy_name_entry.get().strip()
            target_ingots = self._read_positive_int(self.target_count_entry, "목표 제작 개수")
            mb_per_ingot = self._read_positive_int(self.ingot_mb_entry, "주괴 당 mB")
            mode = self.mode_var.get()
            crucible_capacity = None
            if mode == "Crucible":
                crucible_capacity = self._read_positive_int(self.crucible_capacity_entry, "Crucible 최대 mB")

            result = self.calculator.calculate(rows, alloy_name, target_ingots, mb_per_ingot, mode, crucible_capacity)
            self._display_result(result, rows, mb_per_ingot)
        except ValueError as exc:
            self._write_result(f"입력 오류\n\n{exc}")
            self._clear_chart()
        except Exception as exc:
            self._write_result(f"오류가 발생했습니다.\n\n{exc}")
            self._clear_chart()

    def _validate_before_parsing(self):
        if len(self.rows) < 2:
            raise ValueError(MIN_MATERIALS_MESSAGE)

        if any(row.has_empty_field() for row in self.rows):
            raise ValueError(EMPTY_FIELDS_MESSAGE)

        target_entries = [self.alloy_name_entry, self.target_count_entry, self.ingot_mb_entry]
        if self.mode_var.get() == "Crucible":
            target_entries.append(self.crucible_capacity_entry)

        if any(entry.get().strip() == "" for entry in target_entries):
            raise ValueError(EMPTY_FIELDS_MESSAGE)

    def _read_positive_int(self, entry, label: str) -> int:
        value = entry.get().strip()
        try:
            parsed = int(value)
        except ValueError as exc:
            raise ValueError(f"{label}에는 정수를 입력해야 합니다.") from exc
        if parsed <= 0:
            raise ValueError(f"{label}는 0보다 커야 합니다.")
        return parsed

    def _display_result(self, result: CalculationResult, rows: List[MaterialRowData], mb_per_ingot: int):
        if not result.possible:
            self._write_result(f"제작 가능 여부: 불가능\n\n{result.message}\n계산 시간: {result.elapsed:.4f}초")
            self._clear_chart()
            return

        row_lookup = {row.row_id: row for row in rows}
        lines = [
            "제작 가능 여부: 가능",
            f"합금 목표 이름: {result.alloy_name}",
            f"목표 제작 주괴 개수: {result.target_ingots}",
            f"실제 제작 가능한 주괴 개수: {result.actual_ingots}",
            f"총 투입 mB: {result.total_mb}",
            f"필요한 목표 mB: {result.target_mb}",
            f"남는 mB: {result.leftover_mb}",
            f"계산 시간: {result.elapsed:.4f}초",
            "",
            "재료별 투입 mB / 비율",
        ]

        for material, mb in sorted((result.material_mbs or {}).items()):
            if mb <= 0:
                continue
            ratio = (result.material_ratios or {}).get(material, 0.0)
            lines.append(f"- {material}: {mb} mB / {ratio:.6g}%")

        lines.extend(["", "투입해야 하는 아이템 이름과 개수"])
        for row_id, count in sorted((result.row_counts or {}).items()):
            row = row_lookup[row_id]
            lines.append(f"- {row.name} (입력 행 {row_id}, {row.mb_per_item} mB/item): {count}개")

        lines.extend(["", "제약 조건"])
        lines.extend(f"- {note}" for note in (result.constraint_notes or []))

        self._write_result("\n".join(lines))
        self._draw_chart(result)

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
