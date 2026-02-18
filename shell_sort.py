"""
Shell Sort — แอนิเมชัน Manim สไตล์ 3Blue1Brown (ภาษาไทย)

Render แยก Scene:

    manim -pqh shell_sort.py InsertionSortProblem
    manim -pqh shell_sort.py ShellSortIdea
    manim -pqh shell_sort.py ShellSortVisualization
    manim -pqh shell_sort.py BigOAnalysis

Render รวมเป็นวิดีโอเดียว:

    manim -pqh shell_sort.py ShellSortComplete
"""

from manim import *
import numpy as np
import manimpango, os

# ─────────────────── register Kanit font ────────────────────────
_font_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")
for _f in os.listdir(_font_dir) if os.path.isdir(_font_dir) else []:
    if "Kanit" in _f and _f.endswith(".ttf"):
        manimpango.register_font(os.path.join(_font_dir, _f))

THAI_FONT = "Kanit"
Text.set_default(font=THAI_FONT)

# ─────────────────────────── palette ────────────────────────────
BG_COLOR       = "#1b1b2f"
DEFAULT_COLOR  = "#d6d6d6"
ACTIVE_COLOR   = YELLOW
SWAP_COLOR     = RED_C
SORTED_COLOR   = GREEN_C
ARC_COLOR      = BLUE_C
GAP_TEXT_COLOR  = BLUE_B
SUBTITLE_COLOR  = GREY_B
ACCENT_COLOR    = TEAL_B
GROUP_COLORS    = [BLUE_C, TEAL_C, PURPLE_C, ORANGE]

# ─────────────────────────── geometry ───────────────────────────
CELL_SIZE  = 0.72
CELL_GAP   = 0.12
FONT_SIZE  = 28
ARC_STROKE = 1.8


# ═══════════════════════════════════════════════════════════════
#  Shared helpers
# ═══════════════════════════════════════════════════════════════

def make_cell(value: int, color=DEFAULT_COLOR, size=CELL_SIZE) -> VGroup:
    sq = Square(side_length=size, color=color, stroke_width=2)
    sq.set_fill(color, opacity=0.12)
    num = Text(str(value), font_size=FONT_SIZE, color=color)
    num.move_to(sq.get_center())
    cell = VGroup(sq, num)
    cell.value = value
    return cell


def cell_x(index: int, total: int) -> float:
    width = total * CELL_SIZE + (total - 1) * CELL_GAP
    left = -width / 2 + CELL_SIZE / 2
    return left + index * (CELL_SIZE + CELL_GAP)


def position_cell(cell: VGroup, idx: int, total: int, y: float = 0.0):
    cell.move_to(np.array([cell_x(idx, total), y, 0]))


def build_arc(cell_a: VGroup, cell_b: VGroup, color=ARC_COLOR,
              below=False) -> ArcBetweenPoints:
    """Draw an arc between two cells.  *below=True* draws under the array."""
    if below:
        start = cell_a.get_bottom() + DOWN * 0.08
        end   = cell_b.get_bottom() + DOWN * 0.08
        angle = PI / 3 if start[0] < end[0] else -PI / 3
    else:
        start = cell_a.get_top() + UP * 0.08
        end   = cell_b.get_top() + UP * 0.08
        angle = -PI / 3 if start[0] < end[0] else PI / 3
    arc = ArcBetweenPoints(start, end, angle=angle,
                           color=color, stroke_width=ARC_STROKE)
    arc.set_stroke(opacity=0.55)
    return arc


def fade_out_all(scene: Scene, run_time=1.0):
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.wait(0.2)


def make_mini_axes(x_max=50, y_max=2500, width=4.8, height=2.6):
    """Build small axes — no LaTeX needed."""
    axes = Axes(
        x_range=[0, x_max, x_max],
        y_range=[0, y_max, y_max],
        x_length=width,
        y_length=height,
        axis_config={
            "color": GREY_A,
            "stroke_width": 1.2,
            "include_tip": True,
            "tip_length": 0.14,
            "include_numbers": False,
        },
    )
    x_ticks = VGroup()
    for v in [x_max // 2, x_max]:
        lbl = Text(str(v), font_size=12, color=GREY_B)
        lbl.next_to(axes.c2p(v, 0), DOWN, buff=0.12)
        x_ticks.add(lbl)

    y_ticks = VGroup()
    for v in [y_max // 2, y_max]:
        lbl = Text(str(v), font_size=12, color=GREY_B)
        lbl.next_to(axes.c2p(0, v), LEFT, buff=0.12)
        y_ticks.add(lbl)

    n_lbl = Text("n", font_size=14, color=GREY_B)
    n_lbl.next_to(axes.c2p(x_max, 0), DOWN + RIGHT, buff=0.10)
    x_ticks.add(n_lbl)

    return axes, x_ticks, y_ticks


def show_text_block(scene, *lines, wait=2.0, font_size=22,
                    color=SUBTITLE_COLOR, position=None, spacing=1.4):
    """Fade in a multi-line text block, wait, then fade out."""
    text = Text(
        "\n".join(lines),
        font_size=font_size,
        color=color,
        line_spacing=spacing,
    )
    if position is not None:
        text.move_to(position)
    else:
        text.to_edge(UP, buff=0.55)
    scene.play(FadeIn(text, shift=DOWN * 0.15), run_time=0.7)
    scene.wait(wait)
    scene.play(FadeOut(text), run_time=0.5)
    scene.wait(0.2)
    return text


# ═══════════════════════════════════════════════════════════════
#  Scene 1 — ปัญหาของ Insertion Sort
# ═══════════════════════════════════════════════════════════════

class InsertionSortProblem(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # ── title ──────────────────────────────────────────────
        title = Text("Insertion Sort", font_size=48, color=WHITE)
        subtitle = Text(
            "… แล้วทำไมมันถึงช้า?",
            font_size=22, color=SUBTITLE_COLOR,
        )
        subtitle.next_to(title, DOWN, buff=0.35)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)
        self.play(FadeIn(subtitle, shift=UP * 0.2), run_time=0.7)
        self.wait(1.5)
        self.play(FadeOut(title), FadeOut(subtitle), run_time=0.7)
        self.wait(0.3)

        # ── explain insertion sort ─────────────────────────────
        show_text_block(
            self,
            "Insertion Sort ทำงานเหมือนการเรียงไพ่ในมือ",
            "หยิบทีละใบ แล้วเสียบเข้าตำแหน่งที่ถูกต้อง",
            "ง่าย สวยงาม… แต่มีจุดอ่อน",
            wait=3.0, font_size=22,
        )

        show_text_block(
            self,
            "ถ้าไพ่เรียงกลับหมดล่ะ?",
            wait=1.5, font_size=24, color=ACTIVE_COLOR,
        )

        # ── show a reverse-sorted array (worst case) ──────────
        data = [8, 7, 6, 5, 4, 3, 2, 1]
        n = len(data)
        cells = [make_cell(v) for v in data]
        for i, c in enumerate(cells):
            position_cell(c, i, n, y=0.0)

        worst_label = Text("กรณีแย่ที่สุด", font_size=20, color=SWAP_COLOR)
        worst_label.to_edge(UP, buff=0.5)
        self.play(FadeIn(worst_label, shift=DOWN * 0.15), run_time=0.5)
        self.play(
            LaggedStart(
                *[FadeIn(c, shift=UP * 0.25) for c in cells],
                lag_ratio=0.08,
            ),
            run_time=1.0,
        )
        self.wait(1.0)

        # ── demonstrate the pain ───────────────────────────────
        target = cells[-1]
        self.play(
            target[0].animate.set_color(ACTIVE_COLOR).set_fill(ACTIVE_COLOR, 0.18),
            target[1].animate.set_color(ACTIVE_COLOR),
            run_time=0.4,
        )

        arrow = Arrow(
            target.get_bottom() + DOWN * 0.15,
            cells[0].get_bottom() + DOWN * 0.15,
            color=SWAP_COLOR, stroke_width=2.5, buff=0.05,
            max_tip_length_to_length_ratio=0.08,
        )
        travel_note = Text(
            "เลข 1 ต้องเลื่อนข้ามทั้ง 7 ตำแหน่ง!",
            font_size=18, color=SWAP_COLOR,
        )
        travel_note.next_to(arrow, DOWN, buff=0.2)

        self.play(GrowArrow(arrow), run_time=0.7)
        self.play(FadeIn(travel_note, shift=UP * 0.1), run_time=0.5)
        self.wait(2.0)

        # ── swap count text ────────────────────────────────────
        count_text = Text(
            "ทุกตัวอยู่ผิดที่ ต้องเปรียบเทียบถึง n\u00d7(n\u22121)/2 ครั้ง",
            font_size=19, color=SUBTITLE_COLOR,
        )
        count_text.to_edge(DOWN, buff=0.55)
        self.play(FadeIn(count_text, shift=UP * 0.15), run_time=0.6)
        self.wait(2.0)

        # ── O(n²) callout ─────────────────────────────────────
        big_o = Text("O(n\u00b2)", font_size=52, color=SWAP_COLOR)
        big_o.next_to(worst_label, DOWN, buff=0.35)
        self.play(FadeIn(big_o, scale=1.3), run_time=0.7)
        self.wait(2.0)

        fade_out_all(self, run_time=0.7)

        # ── the core problem ───────────────────────────────────
        show_text_block(
            self,
            "ปัญหาหลักคือ Insertion Sort",
            "เลื่อนข้อมูลได้ทีละช่องเท่านั้น",
            "ถ้าอยู่ไกลจากที่ควร ก็ต้องค่อยๆ ขยับไป",
            wait=3.0, font_size=22, color=WHITE,
        )

        # ── tease shell sort ───────────────────────────────────
        show_text_block(
            self,
            "แล้วถ้าเราให้มัน กระโดดข้ามได้ ล่ะ?",
            wait=2.0, font_size=22, color=ACCENT_COLOR,
        )

        tease = Text("นั่นคือแนวคิดของ…", font_size=24, color=SUBTITLE_COLOR)
        tease.shift(UP * 0.3)
        self.play(FadeIn(tease, shift=UP * 0.2), run_time=0.7)
        self.wait(1.0)

        shell_title = Text("Shell Sort", font_size=52, color=WHITE)
        shell_title.next_to(tease, DOWN, buff=0.5)
        self.play(FadeIn(shell_title, scale=1.15), run_time=0.8)
        self.wait(2.0)

        fade_out_all(self, run_time=0.8)


# ═══════════════════════════════════════════════════════════════
#  Scene 2 — Shell Sort: แนวคิด
# ═══════════════════════════════════════════════════════════════

class ShellSortIdea(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # ── title ──────────────────────────────────────────────
        title = Text("Shell Sort \u2014 แนวคิด", font_size=44, color=WHITE)
        subtitle = Text("Donald Shell, 1959", font_size=20, color=SUBTITLE_COLOR)
        subtitle.next_to(title, DOWN, buff=0.30)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=0.8)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(1.5)
        self.play(FadeOut(title), FadeOut(subtitle), run_time=0.6)
        self.wait(0.3)

        # ── explanation ────────────────────────────────────────
        show_text_block(
            self,
            "ไอเดียของ Shell ง่ายมาก:",
            "แทนที่จะเทียบตัวที่อยู่ติดกัน",
            "ให้เทียบตัวที่อยู่ห่างกันก่อน",
            wait=3.0, font_size=22, color=ACCENT_COLOR,
        )

        show_text_block(
            self,
            "เราเลือกระยะห่างที่เรียกว่า 'gap'",
            "แล้วทำ Insertion Sort เฉพาะตัวที่ห่างกัน gap ช่อง",
            wait=2.5, font_size=22,
        )

        # ── gap calculation explanation ────────────────────────
        # 1) show the array first
        data = [8, 3, 6, 1, 5, 2, 7, 4]
        n = len(data)
        cells = [make_cell(v) for v in data]
        for i, c in enumerate(cells):
            position_cell(c, i, n, y=-0.3)

        self.play(
            LaggedStart(
                *[FadeIn(c, shift=UP * 0.2) for c in cells],
                lag_ratio=0.06,
            ),
            run_time=0.8,
        )
        self.wait(0.6)

        # 2) show n = 8, pointing at the array
        n_label = Text("n = 8  (จำนวนสมาชิก)", font_size=22, color=WHITE)
        n_label.next_to(VGroup(*cells), DOWN, buff=0.45)
        self.play(FadeIn(n_label, shift=UP * 0.1), run_time=0.5)
        self.wait(1.0)

        # 3) title + calculation formulas above array
        calc_title = Text("วิธีคำนวณ gap", font_size=30, color=WHITE)
        calc_title.to_edge(UP, buff=0.35)
        self.play(FadeIn(calc_title, shift=DOWN * 0.15), run_time=0.6)
        self.wait(0.5)

        calc_lines = VGroup()
        formulas = [
            ("เริ่มต้น:  gap = n \u00f7 2 = 8 \u00f7 2 = 4", GAP_TEXT_COLOR),
            ("ลดครึ่ง:  gap = 4 \u00f7 2 = 2", GAP_TEXT_COLOR),
            ("ลดอีก:  gap = 2 \u00f7 2 = 1", GAP_TEXT_COLOR),
            ("ลำดับ gap: 4 \u2192 2 \u2192 1", ACCENT_COLOR),
        ]
        for txt, clr in formulas:
            line = Text(txt, font_size=21, color=clr)
            calc_lines.add(line)
        calc_lines.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        calc_lines.next_to(calc_title, DOWN, buff=0.35)

        for i, line in enumerate(calc_lines):
            self.play(FadeIn(line, shift=RIGHT * 0.2), run_time=0.5)
            self.wait(0.8 if i < len(calc_lines) - 1 else 1.5)

        self.wait(1.5)
        # fade out calculation text but keep array on screen
        self.play(
            FadeOut(calc_title), FadeOut(calc_lines), FadeOut(n_label),
            run_time=0.5,
        )
        self.wait(0.3)

        # ── gap = 4 illustration ───────────────────────────────
        # (array cells are already on screen, reposition slightly)
        anims = []
        for i, c in enumerate(cells):
            target = cell_x(i, n) * RIGHT + (-0.5) * UP
            anims.append(c.animate.move_to(target))
        self.play(*anims, run_time=0.4)

        gap_label = Text("gap = 4", font_size=28, color=GAP_TEXT_COLOR)
        gap_label.to_edge(UP, buff=0.5)
        expl = Text("เทียบตัวที่ห่างกัน 4 ช่อง", font_size=19, color=SUBTITLE_COLOR)
        expl.next_to(gap_label, DOWN, buff=0.25)
        self.play(
            FadeIn(gap_label, shift=DOWN * 0.15),
            FadeIn(expl, shift=DOWN * 0.1),
            run_time=0.6,
        )
        self.wait(1.0)

        # ── show index labels above cells ─────────────────────
        idx_labels = VGroup()
        for i in range(n):
            lbl = Text(str(i), font_size=16, color=GREY_B)
            lbl.next_to(cells[i], UP, buff=0.15)
            idx_labels.add(lbl)
        self.play(FadeIn(idx_labels), run_time=0.4)
        self.wait(0.5)

        # ── highlight each subgroup ───────────────────────────
        sub_note = Text(
            "gap = 4 \u2192 แบ่งได้ 4 กลุ่มย่อย",
            font_size=20, color=WHITE,
        )
        sub_note.next_to(expl, DOWN, buff=0.25)
        self.play(FadeIn(sub_note, shift=DOWN * 0.1), run_time=0.5)
        self.wait(0.8)

        all_arcs = VGroup()
        group_labels_vg = VGroup()
        for grp in range(4):
            indices = list(range(grp, n, 4))
            grp_color = GROUP_COLORS[grp % len(GROUP_COLORS)]
            is_below = (grp % 2 == 1)

            # 1) draw arcs first — show connections
            grp_arcs = VGroup()
            for a, b in zip(indices, indices[1:]):
                grp_arcs.add(build_arc(cells[a], cells[b],
                                       color=grp_color, below=is_below))
            all_arcs.add(grp_arcs)
            self.play(FadeIn(grp_arcs), run_time=0.4)

            # 2) then highlight cells + move index labels along the arcs
            cell_anims = []
            for idx in indices:
                cell_anims.extend([
                    cells[idx][0].animate.set_color(grp_color)
                                 .set_fill(grp_color, 0.25),
                    cells[idx][1].animate.set_color(grp_color),
                ])
            self.play(*cell_anims, run_time=0.35)

            # move labels via Transform (new Text targets)
            lbl_anims = []
            for idx in indices:
                new_lbl = Text(str(idx), font_size=16, color=grp_color)
                if is_below:
                    new_lbl.next_to(cells[idx], DOWN, buff=0.25)
                else:
                    new_lbl.next_to(cells[idx], UP, buff=0.25)
                lbl_anims.append(Transform(idx_labels[idx], new_lbl))
            self.play(*lbl_anims, run_time=0.4)

            # group label
            pos_str = ", ".join(str(i) for i in indices)
            vals_str = ", ".join(str(data[i]) for i in indices)
            grp_lbl = Text(
                f"กลุ่ม {grp + 1}  (ช่อง {pos_str}): [{vals_str}]",
                font_size=15, color=grp_color,
            )
            group_labels_vg.add(grp_lbl)

            self.wait(0.5)

        # show group labels stacked below array
        group_labels_vg.arrange(DOWN, buff=0.13, aligned_edge=LEFT)
        group_labels_vg.next_to(VGroup(*cells), DOWN, buff=0.5)
        self.play(FadeIn(group_labels_vg, shift=UP * 0.1), run_time=0.5)
        self.wait(2.0)

        # ── highlight pair 8 & 5 ──────────────────────────────
        note1 = Text(
            "8 กับ 5 เทียบกัน \u2192 สลับ! กระโดดไป 4 ช่องทันที",
            font_size=18, color=ACTIVE_COLOR,
        )
        note1.next_to(group_labels_vg, DOWN, buff=0.3)
        self.play(
            cells[0][0].animate.set_color(ACTIVE_COLOR).set_fill(ACTIVE_COLOR, 0.22),
            cells[0][1].animate.set_color(ACTIVE_COLOR),
            cells[4][0].animate.set_color(ACTIVE_COLOR).set_fill(ACTIVE_COLOR, 0.22),
            cells[4][1].animate.set_color(ACTIVE_COLOR),
            FadeIn(note1, shift=UP * 0.1),
            run_time=0.5,
        )
        self.wait(2.5)

        fade_out_all(self, run_time=0.6)

        # ── the shrinking gap explanation ──────────────────────
        show_text_block(
            self,
            "แค่รอบเดียว gap=4 ข้อมูลก็เริ่มเป็นระเบียบ",
            "จากนั้นลด gap \u2192 2 \u2192 1",
            "แต่ละรอบงานน้อยลงเรื่อยๆ",
            wait=3.0, font_size=22,
        )

        show_text_block(
            self,
            "พอ gap = 1 ก็คือ Insertion Sort ธรรมดา",
            "แต่ข้อมูลเกือบเรียงแล้ว \u2014 ทำงานเร็วมาก!",
            wait=3.0, font_size=22, color=ACCENT_COLOR,
        )


# ═══════════════════════════════════════════════════════════════
#  Scene 3 — Shell Sort จำลองการทำงาน
# ═══════════════════════════════════════════════════════════════

class ShellSortVisualization(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # ── data ────────────────────────────────────────────────
        data = [8, 3, 6, 1, 5, 2, 7, 4]
        n = len(data)

        # ── title ───────────────────────────────────────────────
        title = Text("Shell Sort \u2014 มาดูกันเลย", font_size=42, color=WHITE)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(title), run_time=0.6)
        self.wait(0.3)

        # ── build array ────────────────────────────────────────
        cells = [make_cell(v) for v in data]
        for i, c in enumerate(cells):
            position_cell(c, i, n, y=-0.3)

        start_label = Text(
            "อาร์เรย์ของเรา มาเรียงกัน",
            font_size=20, color=SUBTITLE_COLOR,
        )
        start_label.to_edge(UP, buff=0.45)
        self.play(FadeIn(start_label, shift=DOWN * 0.1), run_time=0.5)

        self.play(
            LaggedStart(
                *[FadeIn(c, shift=UP * 0.25) for c in cells],
                lag_ratio=0.08,
            ),
            run_time=1.0,
        )
        self.wait(1.0)
        self.play(FadeOut(start_label), run_time=0.4)
        self.wait(0.2)

        # ── index labels above cells ──────────────────────────
        idx_labels = VGroup()
        for i in range(n):
            lbl = Text(str(i), font_size=14, color=GREY_B)
            lbl.next_to(cells[i], UP, buff=0.12)
            idx_labels.add(lbl)
        self.play(FadeIn(idx_labels), run_time=0.3)
        self.wait(0.2)

        # ── gap sequence ───────────────────────────────────────
        gap_seq = []
        g = n // 2
        while g >= 1:
            gap_seq.append(g)
            g //= 2   # 4, 2, 1

        gap_label = Text("gap = ", font_size=26, color=GAP_TEXT_COLOR)
        gap_value = Text(str(gap_seq[0]), font_size=26, color=GAP_TEXT_COLOR)
        gap_display = VGroup(gap_label, gap_value).arrange(RIGHT, buff=0.08)
        gap_display.to_edge(UP, buff=0.50)

        pass_count = 0

        self.play(FadeIn(gap_display, shift=DOWN * 0.15), run_time=0.5)
        self.wait(0.3)

        # ─── main sorting loop ─────────────────────────────────
        for gap_idx, gap in enumerate(gap_seq):
            pass_count += 1

            new_val = Text(str(gap), font_size=26, color=GAP_TEXT_COLOR)
            new_val.move_to(gap_value)
            self.play(ReplacementTransform(gap_value, new_val), run_time=0.4)
            gap_value = new_val
            self.wait(0.2)

            pass_label = Text(
                f"รอบ {pass_count}  (gap = {gap})",
                font_size=20, color=ACCENT_COLOR,
            )
            pass_label.next_to(gap_display, DOWN, buff=0.22)
            self.play(FadeIn(pass_label, shift=DOWN * 0.1), run_time=0.4)
            self.wait(0.3)

            # ── highlight subgroups ────────────────────────────
            num_groups = min(gap, n)
            if num_groups == 1:
                subgroup_note = Text(
                    "กลุ่มเดียว \u2014 Insertion Sort ปกติ",
                    font_size=17, color=WHITE,
                )
            else:
                subgroup_note = Text(
                    f"มี {num_groups} กลุ่มย่อย",
                    font_size=17, color=WHITE,
                )
            subgroup_note.next_to(pass_label, DOWN, buff=0.18)
            self.play(FadeIn(subgroup_note, shift=DOWN * 0.1), run_time=0.3)

            arcs = VGroup()
            for grp in range(gap):
                indices = list(range(grp, n, gap))
                grp_color = GROUP_COLORS[grp % len(GROUP_COLORS)]
                is_below = (grp % 2 == 1)

                # 1) draw arcs first — show connections
                grp_arcs = VGroup()
                for a, b in zip(indices, indices[1:]):
                    grp_arcs.add(build_arc(cells[a], cells[b],
                                           color=grp_color, below=is_below))
                arcs.add(grp_arcs)
                self.play(FadeIn(grp_arcs), run_time=0.35)

                # 2) then highlight cells + move index labels
                cell_anims = []
                for idx in indices:
                    cell_anims.extend([
                        cells[idx][0].animate.set_color(grp_color)
                                     .set_fill(grp_color, 0.22),
                        cells[idx][1].animate.set_color(grp_color),
                    ])
                self.play(*cell_anims, run_time=0.3)

                # move labels via Transform (new Text targets)
                lbl_anims = []
                for idx in indices:
                    new_lbl = Text(str(idx), font_size=14, color=grp_color)
                    if is_below:
                        new_lbl.next_to(cells[idx], DOWN, buff=0.25)
                    else:
                        new_lbl.next_to(cells[idx], UP, buff=0.25)
                    lbl_anims.append(Transform(idx_labels[idx], new_lbl))
                self.play(*lbl_anims, run_time=0.35)
                self.wait(0.4)

            self.wait(0.5)

            # reset cell colors before sorting
            reset_cell = []
            for i_r, c_r in enumerate(cells):
                reset_cell.extend([
                    c_r[0].animate.set_color(DEFAULT_COLOR)
                                  .set_fill(DEFAULT_COLOR, 0.12),
                    c_r[1].animate.set_color(DEFAULT_COLOR),
                ])
            self.play(*reset_cell, run_time=0.3)

            # reset labels back to above via Transform
            reset_lbl = []
            for i_r in range(n):
                new_lbl = Text(str(i_r), font_size=14, color=GREY_B)
                new_lbl.next_to(cells[i_r], UP, buff=0.12)
                reset_lbl.append(Transform(idx_labels[i_r], new_lbl))
            self.play(*reset_lbl, run_time=0.25)
            self.play(FadeOut(subgroup_note), run_time=0.25)
            self.wait(0.3)

            # contextual notes
            if gap_idx == 0:
                note = Text(
                    "กระโดดใหญ่ก่อน \u2014 จัดการความวุ่นวายหลักๆ",
                    font_size=18, color=SUBTITLE_COLOR,
                )
                note.to_edge(DOWN, buff=0.5)
                self.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
                self.wait(1.5)
                self.play(FadeOut(note), run_time=0.3)

            if gap == 2:
                note = Text(
                    "gap เล็กลง \u2014 ปรับจูนละเอียดขึ้น",
                    font_size=18, color=SUBTITLE_COLOR,
                )
                note.to_edge(DOWN, buff=0.5)
                self.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
                self.wait(1.5)
                self.play(FadeOut(note), run_time=0.3)

            if gap == 1:
                note = Text(
                    "gap = 1 คือ Insertion Sort ปกติ \u2014 ดูว่าเหลืองานน้อยแค่ไหน",
                    font_size=18, color=SUBTITLE_COLOR,
                )
                note.to_edge(DOWN, buff=0.5)
                self.play(FadeIn(note, shift=UP * 0.1), run_time=0.5)
                self.wait(2.0)
                self.play(FadeOut(note), run_time=0.3)

            # ── gapped insertion sort ──────────────────────────
            swap_count = 0
            ok_count = 0
            for i in range(gap, n):
                j = i
                did_swap = False
                while j >= gap and data[j - gap] > data[j]:
                    a, b = j - gap, j
                    swap_count += 1
                    did_swap = True

                    self.play(
                        cells[a][0].animate.set_color(ACTIVE_COLOR)
                                   .set_fill(ACTIVE_COLOR, 0.18),
                        cells[a][1].animate.set_color(ACTIVE_COLOR),
                        cells[b][0].animate.set_color(ACTIVE_COLOR)
                                   .set_fill(ACTIVE_COLOR, 0.18),
                        cells[b][1].animate.set_color(ACTIVE_COLOR),
                        run_time=0.5,
                    )
                    self.wait(0.25)

                    self.play(
                        cells[a][0].animate.set_color(SWAP_COLOR)
                                   .set_fill(SWAP_COLOR, 0.22),
                        cells[a][1].animate.set_color(SWAP_COLOR),
                        cells[b][0].animate.set_color(SWAP_COLOR)
                                   .set_fill(SWAP_COLOR, 0.22),
                        cells[b][1].animate.set_color(SWAP_COLOR),
                        run_time=0.3,
                    )

                    # swap
                    pos_a = cells[a].get_center()
                    pos_b = cells[b].get_center()
                    self.play(
                        cells[a].animate.move_to(pos_b),
                        cells[b].animate.move_to(pos_a),
                        run_time=0.6,
                        rate_func=smooth,
                    )

                    cells[a], cells[b] = cells[b], cells[a]
                    data[a], data[b] = data[b], data[a]

                    self.play(
                        cells[a][0].animate.set_color(DEFAULT_COLOR)
                                   .set_fill(DEFAULT_COLOR, 0.12),
                        cells[a][1].animate.set_color(DEFAULT_COLOR),
                        cells[b][0].animate.set_color(DEFAULT_COLOR)
                                   .set_fill(DEFAULT_COLOR, 0.12),
                        cells[b][1].animate.set_color(DEFAULT_COLOR),
                        run_time=0.3,
                    )
                    self.wait(0.15)
                    j -= gap

                # ── no swap needed: flash green ───────────────
                if not did_swap and i - gap >= 0:
                    a, b = i - gap, i
                    ok_count += 1
                    self.play(
                        cells[a][0].animate.set_color(SORTED_COLOR)
                                   .set_fill(SORTED_COLOR, 0.22),
                        cells[a][1].animate.set_color(SORTED_COLOR),
                        cells[b][0].animate.set_color(SORTED_COLOR)
                                   .set_fill(SORTED_COLOR, 0.22),
                        cells[b][1].animate.set_color(SORTED_COLOR),
                        run_time=0.3,
                    )
                    self.wait(0.35)
                    self.play(
                        cells[a][0].animate.set_color(DEFAULT_COLOR)
                                   .set_fill(DEFAULT_COLOR, 0.12),
                        cells[a][1].animate.set_color(DEFAULT_COLOR),
                        cells[b][0].animate.set_color(DEFAULT_COLOR)
                                   .set_fill(DEFAULT_COLOR, 0.12),
                        cells[b][1].animate.set_color(DEFAULT_COLOR),
                        run_time=0.25,
                    )

            swap_info = Text(
                f"รอบ {pass_count} เสร็จ \u2014 สลับ {swap_count} ครั้ง, ถูกที่แล้ว {ok_count} คู่",
                font_size=18, color=SUBTITLE_COLOR,
            )
            swap_info.to_edge(DOWN, buff=0.5)
            self.play(FadeIn(swap_info, shift=UP * 0.1), run_time=0.4)
            self.wait(2.5)
            self.play(FadeOut(swap_info), run_time=0.3)

            self.play(FadeOut(arcs), FadeOut(pass_label), run_time=0.4)
            self.wait(0.2)

        # ── sorted! ────────────────────────────────────────────
        self.play(FadeOut(gap_display), run_time=0.3)
        self.wait(0.2)

        sorted_label = Text("เรียงเสร็จแล้ว!", font_size=36, color=SORTED_COLOR)
        sorted_label.to_edge(UP, buff=0.55)

        self.play(
            LaggedStart(
                *[
                    AnimationGroup(
                        c[0].animate.set_color(SORTED_COLOR)
                                    .set_fill(SORTED_COLOR, 0.20),
                        c[1].animate.set_color(SORTED_COLOR),
                    )
                    for c in cells
                ],
                lag_ratio=0.09,
            ),
            FadeIn(sorted_label, shift=DOWN * 0.2),
            run_time=1.5,
        )
        self.wait(2.5)

        closing = Text(
            "เห็นมั้ย? แต่ละรอบงานน้อยลงเรื่อยๆ\n"
            "เพราะรอบก่อนจัดการเรื่องใหญ่ไปแล้ว",
            font_size=20, color=SUBTITLE_COLOR, line_spacing=1.4,
        )
        closing.next_to(VGroup(*cells), DOWN, buff=0.75)
        self.play(FadeIn(closing, shift=UP * 0.2), run_time=0.7)
        self.wait(3.0)

        fade_out_all(self, run_time=0.8)


# ═══════════════════════════════════════════════════════════════
#  Scene 4 — วิเคราะห์ Big-O
# ═══════════════════════════════════════════════════════════════

class BigOAnalysis(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # ── title ──────────────────────────────────────────────
        title = Text("เร็วแค่ไหน?", font_size=44, color=WHITE)
        subtitle = Text("วิเคราะห์ Big-O", font_size=22, color=SUBTITLE_COLOR)
        subtitle.next_to(title, DOWN, buff=0.30)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=0.8)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.wait(1.5)
        self.play(FadeOut(title), FadeOut(subtitle), run_time=0.6)
        self.wait(0.3)

        # ── intro ──────────────────────────────────────────────
        show_text_block(
            self,
            "ความเร็วของ Shell Sort ขึ้นกับลำดับ gap ที่เลือก",
            "มาดู 3 กรณีกัน",
            wait=2.5, font_size=22,
        )

        # ════════════════════════════════════════════════════════
        #  Best Case — O(n log n)
        # ════════════════════════════════════════════════════════
        best_title = Text("กรณีดีที่สุด", font_size=36, color=SORTED_COLOR)
        best_title.to_edge(UP, buff=0.40)

        best_formula = Text("O(n log n)", font_size=44, color=SORTED_COLOR)
        best_formula.next_to(best_title, DOWN, buff=0.35)

        self.play(FadeIn(best_title, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(best_formula, scale=1.2), run_time=0.7)
        self.wait(0.8)

        b_axes, b_xt, b_yt = make_mini_axes(x_max=50, y_max=300, width=4.5, height=2.2)
        b_axes_group = VGroup(b_axes, b_xt, b_yt)
        b_axes_group.next_to(best_formula, DOWN, buff=0.40).shift(LEFT * 1.8)

        b_curve = b_axes.plot(
            lambda x: x * np.log2(max(x, 1)),
            x_range=[1, 50],
            color=SORTED_COLOR, stroke_width=2.5,
        )

        self.play(FadeIn(b_axes_group), run_time=0.5)
        self.play(Create(b_curve), run_time=2.5, rate_func=smooth)
        self.wait(0.5)

        best_expl = Text(
            "ข้อมูลเกือบเรียงอยู่แล้ว\nแต่ละรอบแค่ตรวจผ่านไป\nรวมแค่ O(n log n)",
            font_size=17, color=SUBTITLE_COLOR, line_spacing=1.35,
        )
        best_expl.next_to(b_axes_group, RIGHT, buff=0.45).align_to(b_axes_group, UP)

        self.play(FadeIn(best_expl, shift=LEFT * 0.15), run_time=0.7)
        self.wait(4.0)
        fade_out_all(self, run_time=0.6)

        # ════════════════════════════════════════════════════════
        #  Average Case — O(n^1.3) to O(n^1.5)
        # ════════════════════════════════════════════════════════
        avg_title = Text("กรณีเฉลี่ย", font_size=36, color=ACCENT_COLOR)
        avg_title.to_edge(UP, buff=0.40)

        avg_formula = Text(
            "\u2248 O(n^1.3)  ถึง  O(n^1.5)",
            font_size=38, color=ACCENT_COLOR,
        )
        avg_formula.next_to(avg_title, DOWN, buff=0.35)

        self.play(FadeIn(avg_title, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(avg_formula, scale=1.2), run_time=0.7)
        self.wait(0.8)

        a_axes, a_xt, a_yt = make_mini_axes(x_max=50, y_max=300, width=4.5, height=2.2)
        a_axes_group = VGroup(a_axes, a_xt, a_yt)
        a_axes_group.next_to(avg_formula, DOWN, buff=0.40).shift(LEFT * 1.8)

        a_curve = a_axes.plot(
            lambda x: x ** 1.3,
            x_range=[1, 50],
            color=ACCENT_COLOR, stroke_width=2.5,
        )

        self.play(FadeIn(a_axes_group), run_time=0.5)
        self.play(Create(a_curve), run_time=2.5, rate_func=smooth)
        self.wait(0.5)

        avg_expl = Text(
            "ข้อมูลสุ่มทั่วไป\nShell Sort ทำได้ราว O(n^1.3) ถึง O(n^1.5)\nดีกว่า O(n\u00b2) มาก",
            font_size=17, color=SUBTITLE_COLOR, line_spacing=1.35,
        )
        avg_expl.next_to(a_axes_group, RIGHT, buff=0.45).align_to(a_axes_group, UP)

        self.play(FadeIn(avg_expl, shift=LEFT * 0.15), run_time=0.7)
        self.wait(4.0)
        fade_out_all(self, run_time=0.6)

        # ════════════════════════════════════════════════════════
        #  Worst Case — O(n²)
        # ════════════════════════════════════════════════════════
        worst_title = Text("กรณีแย่ที่สุด", font_size=36, color=SWAP_COLOR)
        worst_title.to_edge(UP, buff=0.40)

        worst_formula = Text("O(n\u00b2)", font_size=44, color=SWAP_COLOR)
        worst_formula.next_to(worst_title, DOWN, buff=0.35)

        self.play(FadeIn(worst_title, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(worst_formula, scale=1.2), run_time=0.7)
        self.wait(0.8)

        w_axes, w_xt, w_yt = make_mini_axes(x_max=50, y_max=2500, width=4.5, height=2.2)
        w_axes_group = VGroup(w_axes, w_xt, w_yt)
        w_axes_group.next_to(worst_formula, DOWN, buff=0.40).shift(LEFT * 1.8)

        w_curve = w_axes.plot(
            lambda x: x ** 2,
            x_range=[1, 50],
            color=SWAP_COLOR, stroke_width=2.5,
        )

        self.play(FadeIn(w_axes_group), run_time=0.5)
        self.play(Create(w_curve), run_time=2.5, rate_func=smooth)
        self.wait(0.5)

        worst_expl = Text(
            "ด้วยลำดับ gap ดั้งเดิม (n/2, n/4, \u2026, 1)\nกลับไปที่ O(n\u00b2)\nลำดับที่ดีกว่า ลดเหลือ O(n^(4/3))",
            font_size=17, color=SUBTITLE_COLOR, line_spacing=1.35,
        )
        worst_expl.next_to(w_axes_group, RIGHT, buff=0.45).align_to(w_axes_group, UP)

        self.play(FadeIn(worst_expl, shift=LEFT * 0.15), run_time=0.7)
        self.wait(4.0)
        fade_out_all(self, run_time=0.6)

        # ════════════════════════════════════════════════════════
        #  Comparison Graph
        # ════════════════════════════════════════════════════════
        graph_title = Text("เปรียบเทียบทั้ง 3 กรณี", font_size=30, color=WHITE)
        graph_title.to_edge(UP, buff=0.30)
        self.play(FadeIn(graph_title, shift=DOWN * 0.15), run_time=0.6)
        self.wait(0.4)

        axes = Axes(
            x_range=[0, 50, 10],
            y_range=[0, 2500, 500],
            x_length=6.5,
            y_length=3.2,
            axis_config={
                "color": GREY_A,
                "stroke_width": 1.5,
                "include_tip": True,
                "tip_length": 0.14,
                "include_numbers": False,
            },
        )
        axes.shift(DOWN * 0.15 + LEFT * 0.3)

        x_tick_labels = VGroup()
        for val in [10, 20, 30, 40, 50]:
            lbl = Text(str(val), font_size=13, color=GREY_B)
            lbl.next_to(axes.c2p(val, 0), DOWN, buff=0.10)
            x_tick_labels.add(lbl)

        y_tick_labels = VGroup()
        for val in [500, 1000, 1500, 2000, 2500]:
            lbl = Text(str(val), font_size=12, color=GREY_B)
            lbl.next_to(axes.c2p(0, val), LEFT, buff=0.10)
            y_tick_labels.add(lbl)

        x_label = Text("n", font_size=15, color=GREY_B)
        x_label.next_to(axes.c2p(50, 0), DOWN, buff=0.22)
        y_label = Text("ops", font_size=15, color=GREY_B)
        y_label.next_to(axes.c2p(0, 2500), LEFT, buff=0.22)

        self.play(
            Create(axes), FadeIn(x_label), FadeIn(y_label),
            FadeIn(x_tick_labels), FadeIn(y_tick_labels),
            run_time=1.0,
        )
        self.wait(0.5)

        # ── Best case: n log n ─────────────────────────────────
        best_graph = axes.plot(
            lambda x: x * np.log2(max(x, 1)),
            x_range=[1, 50],
            color=SORTED_COLOR, stroke_width=2.8,
        )
        best_lbl = Text("O(n log n)", font_size=14, color=SORTED_COLOR)
        best_lbl.next_to(axes.c2p(50, 50 * np.log2(50)), UR, buff=0.08)

        self.play(Create(best_graph), FadeIn(best_lbl), run_time=2.0)
        self.wait(0.8)

        note = Text("เส้นเขียว \u2014 กรณีดีสุด โตช้ามาก", font_size=16, color=SORTED_COLOR)
        note.to_edge(DOWN, buff=0.45)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
        self.wait(2.5)
        self.play(FadeOut(note), run_time=0.3)

        # ── Average case: n^1.5 ────────────────────────────────
        avg_graph = axes.plot(
            lambda x: x ** 1.5,
            x_range=[1, 50],
            color=ACCENT_COLOR, stroke_width=2.8,
        )
        avg_lbl = Text("\u2248 O(n^1.3\u2013n^1.5)", font_size=13, color=ACCENT_COLOR)
        avg_lbl.next_to(axes.c2p(50, 50 ** 1.5), RIGHT, buff=0.10)

        self.play(Create(avg_graph), FadeIn(avg_lbl), run_time=2.0)
        self.wait(0.8)

        note = Text("เส้นฟ้า \u2014 กรณีเฉลี่ย อยู่ตรงกลาง", font_size=16, color=ACCENT_COLOR)
        note.to_edge(DOWN, buff=0.45)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
        self.wait(2.5)
        self.play(FadeOut(note), run_time=0.3)

        # ── Worst case: n² ─────────────────────────────────────
        worst_graph = axes.plot(
            lambda x: x ** 2,
            x_range=[1, 50],
            color=SWAP_COLOR, stroke_width=2.8,
        )
        worst_lbl = Text("O(n\u00b2)", font_size=14, color=SWAP_COLOR)
        worst_lbl.next_to(axes.c2p(50, 2500), RIGHT, buff=0.10)

        self.play(Create(worst_graph), FadeIn(worst_lbl), run_time=2.0)
        self.wait(0.8)

        note = Text("เส้นแดง \u2014 กรณีแย่สุด พุ่งขึ้นเร็ว", font_size=16, color=SWAP_COLOR)
        note.to_edge(DOWN, buff=0.45)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
        self.wait(2.5)
        self.play(FadeOut(note), run_time=0.3)

        # ── gap explanation ────────────────────────────────────
        self.wait(0.3)
        gap_note = Text(
            "ช่องว่างระหว่างเส้นแดงกับเส้นฟ้า\n"
            "คือสิ่งที่ Shell Sort ช่วยประหยัดได้",
            font_size=16, color=SUBTITLE_COLOR, line_spacing=1.3,
        )
        gap_note.to_edge(DOWN, buff=0.40)
        self.play(FadeIn(gap_note, shift=UP * 0.15), run_time=0.6)
        self.wait(4.0)
        self.play(FadeOut(gap_note), run_time=0.4)
        self.wait(0.3)

        fade_out_all(self, run_time=0.7)

        # ════════════════════════════════════════════════════════
        #  Summary Table
        # ════════════════════════════════════════════════════════
        summary_title = Text("สรุป", font_size=38, color=WHITE)
        summary_title.to_edge(UP, buff=0.45)
        self.play(FadeIn(summary_title, shift=DOWN * 0.15), run_time=0.6)
        self.wait(0.3)

        rows = VGroup()
        cases = [
            ("กรณีดีสุด",     "O(n log n)",                    SORTED_COLOR),
            ("กรณีเฉลี่ย",   "\u2248 O(n^1.3) \u2013 O(n^1.5)", ACCENT_COLOR),
            ("กรณีแย่สุด",   "O(n\u00b2)",                    SWAP_COLOR),
        ]
        for label_str, formula_str, color in cases:
            lbl = Text(label_str, font_size=24, color=color)
            frm = Text(formula_str, font_size=28, color=color)
            row = VGroup(lbl, frm).arrange(RIGHT, buff=0.7)
            rows.add(row)

        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        rows.next_to(summary_title, DOWN, buff=0.55)

        self.play(
            LaggedStart(
                *[FadeIn(r, shift=RIGHT * 0.2) for r in rows],
                lag_ratio=0.30,
            ),
            run_time=1.5,
        )
        self.wait(3.0)

        space_note = Text(
            "Space Complexity = O(1) \u2014 เรียงในที่เดิม ไม่ใช้หน่วยความจำเพิ่ม",
            font_size=20, color=SUBTITLE_COLOR,
        )
        space_note.next_to(rows, DOWN, buff=0.55)
        self.play(FadeIn(space_note, shift=UP * 0.15), run_time=0.6)
        self.wait(2.5)

        fade_out_all(self, run_time=0.7)

        # ════════════════════════════════════════════════════════
        #  Final Thoughts
        # ════════════════════════════════════════════════════════
        show_text_block(
            self,
            "Shell Sort อาจไม่เร็วเท่า Quick Sort หรือ Merge Sort",
            "แต่เขียนง่าย ไม่ใช้หน่วยความจำเพิ่ม",
            "แค่ไอเดียเดียว 'กระโดดใหญ่ก่อน'",
            "ก็เปลี่ยน algorithm ที่ช้า ให้ใช้งานได้จริง",
            wait=4.0, font_size=22, color=ACCENT_COLOR,
        )

        # ── end card ───────────────────────────────────────────
        end_text = Text("Shell Sort", font_size=48, color=WHITE)
        end_sub = Text(
            "ไอเดียเล็กๆ ที่สร้างความต่างได้มาก",
            font_size=20, color=SUBTITLE_COLOR,
        )
        end_sub.next_to(end_text, DOWN, buff=0.35)
        self.play(FadeIn(end_text, scale=1.1), run_time=0.8)
        self.play(FadeIn(end_sub, shift=UP * 0.15), run_time=0.6)
        self.wait(2.5)

        fade_out_all(self, run_time=1.0)
        self.wait(0.3)


# ═══════════════════════════════════════════════════════════════
#  Combined — ทุก Scene รวมเป็นวิดีโอเดียว
# ═══════════════════════════════════════════════════════════════

class ShellSortComplete(Scene):
    """เล่นทั้ง 4 ส่วนต่อเนื่องกันเป็นคลิปเดียว"""

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ส่วนที่ 1 — ปัญหาของ Insertion Sort
        InsertionSortProblem.construct(self)

        # ส่วนที่ 2 — แนวคิด Shell Sort
        ShellSortIdea.construct(self)

        # ส่วนที่ 3 — จำลองการทำงาน
        ShellSortVisualization.construct(self)

        # ส่วนที่ 4 — วิเคราะห์ Big-O
        BigOAnalysis.construct(self)
