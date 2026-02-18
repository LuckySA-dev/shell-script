"""Minimal test: do labels actually move?"""
from manim import *
import numpy as np

class TestLabelMove(Scene):
    def construct(self):
        self.camera.background_color = "#1b1b2f"

        # Create 4 cells
        cells = VGroup()
        for i in range(4):
            sq = Square(side_length=0.72, color=WHITE, stroke_width=2)
            sq.set_fill(WHITE, opacity=0.12)
            num = Text(str(i * 2 + 1), font_size=28, color=WHITE)
            num.move_to(sq.get_center())
            cell = VGroup(sq, num)
            cell.move_to(np.array([-2.0 + i * 1.0, 0, 0]))
            cells.add(cell)

        self.play(FadeIn(cells))

        # Create idx_labels above each cell (VGroup)
        idx_labels = VGroup()
        for i in range(4):
            lbl = Text(str(i), font_size=16, color=GREY_B)
            lbl.next_to(cells[i], UP, buff=0.15)
            idx_labels.add(lbl)
        self.play(FadeIn(idx_labels))
        self.wait(1)

        # --- TEST 1: move labels 0,2 DOWN using .animate.move_to ---
        print("=== TEST: moving labels DOWN ===")
        lbl_anims = []
        for idx in [1, 3]:
            target = cells[idx].get_bottom() + DOWN * 0.3
            before = idx_labels[idx].get_center()
            print(f"  Label {idx}: before={before}, target={target}")
            lbl_anims.append(
                idx_labels[idx].animate.move_to(target).set_color(RED))
        self.play(*lbl_anims, run_time=1.0)
        self.wait(1)

        # Print positions after
        for idx in [1, 3]:
            after = idx_labels[idx].get_center()
            print(f"  Label {idx}: after={after}")

        self.wait(2)
