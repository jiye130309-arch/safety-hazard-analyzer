from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


OUT = Path(__file__).resolve().parents[1] / "presentations" / "Break_Time_in_Campus_Ideation.pptx"

FONT = "Poppins"

NAVY = RGBColor(22, 44, 78)
BLUE = RGBColor(37, 99, 235)
BLUE_DARK = RGBColor(29, 78, 216)
SKY = RGBColor(125, 211, 252)
MINT = RGBColor(187, 247, 208)
GREEN = RGBColor(34, 197, 94)
GREEN_DARK = RGBColor(22, 163, 74)
TEAL = RGBColor(20, 184, 166)
GOLD = RGBColor(245, 158, 11)
CREAM = RGBColor(255, 251, 235)
WHITE = RGBColor(255, 255, 255)
OFFWHITE = RGBColor(247, 251, 255)
PALE_BLUE = RGBColor(229, 246, 255)
PALE_GREEN = RGBColor(231, 255, 240)
GREY = RGBColor(100, 116, 139)
LIGHT_GREY = RGBColor(226, 232, 240)
DARK_GREY = RGBColor(51, 65, 85)
BLACK = RGBColor(15, 23, 42)
PINK = RGBColor(251, 207, 232)
ORANGE = RGBColor(251, 191, 36)

SLIDE_W = 13.333333
SLIDE_H = 7.5


def I(value):
    return Inches(value)


def pt(value):
    return Pt(value)


def hex_color(color):
    return f"{color[0]:02X}{color[1]:02X}{color[2]:02X}"


def set_line(shape, color=LIGHT_GREY, width=1, transparency=0):
    try:
        shape.line.fill.solid()
        shape.line.color.rgb = color
        shape.line.width = pt(width)
        shape.line.transparency = transparency
    except Exception:
        pass


def no_line(shape):
    try:
        shape.line.fill.background()
    except Exception:
        try:
            shape.line.transparency = 1
        except Exception:
            pass


def set_fill(shape, color, transparency=0):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.fill.transparency = transparency


def set_gradient(shape, stops, angle=45):
    """Apply an editable PowerPoint gradient fill using OOXML."""
    sp_pr = shape.element.spPr
    for child in list(sp_pr):
        if child.tag in {
            qn("a:solidFill"),
            qn("a:gradFill"),
            qn("a:pattFill"),
            qn("a:noFill"),
        }:
            sp_pr.remove(child)

    grad = OxmlElement("a:gradFill")
    grad.set("rotWithShape", "1")
    gs_lst = OxmlElement("a:gsLst")
    for pos, color in stops:
        gs = OxmlElement("a:gs")
        gs.set("pos", str(int(pos * 100000)))
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", hex_color(color))
        gs.append(srgb)
        gs_lst.append(gs)
    grad.append(gs_lst)
    lin = OxmlElement("a:lin")
    lin.set("ang", str(int(angle * 60000)))
    lin.set("scaled", "1")
    grad.append(lin)
    sp_pr.insert(0, grad)


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=18,
    color=NAVY,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    transparency=0,
    line_spacing=1.0,
):
    box = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = I(0.02)
    tf.margin_right = I(0.02)
    tf.margin_top = I(0.01)
    tf.margin_bottom = I(0.01)
    tf.word_wrap = True
    tf.vertical_anchor = valign

    lines = str(text).split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.color.transparency = transparency
    return box


def add_section_title(slide, title, kicker=None):
    if kicker:
        add_pill(slide, kicker, 0.7, 0.35, 2.35, 0.33, BLUE, WHITE, size=10)
    add_text(slide, title, 0.7, 0.58, 7.8, 0.55, size=27, color=NAVY, bold=True)
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0.7, 1.12, 1.0, 0.06, GREEN, line=False)


def add_shape(slide, shape_type, x, y, w, h, fill, transparency=0, line=True, line_color=LIGHT_GREY, radius=True):
    shape = slide.shapes.add_shape(shape_type, I(x), I(y), I(w), I(h))
    set_fill(shape, fill, transparency)
    if line:
        set_line(shape, line_color, 1, 0)
    else:
        no_line(shape)
    return shape


def add_card(slide, x, y, w, h, fill=WHITE, line_color=RGBColor(220, 234, 245), shadow=True):
    if shadow:
        shadow_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x + 0.06), I(y + 0.08), I(w), I(h))
        set_fill(shadow_shape, NAVY, 0.88)
        no_line(shadow_shape)
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(y), I(w), I(h))
    set_fill(card, fill)
    set_line(card, line_color, 1)
    return card


def add_pill(slide, text, x, y, w, h, fill, color=WHITE, size=11, bold=True, line_color=None):
    pill = add_shape(
        slide,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        x,
        y,
        w,
        h,
        fill,
        line=line_color is not None,
        line_color=line_color or fill,
    )
    add_text(slide, text, x + 0.08, y + 0.065, w - 0.16, h - 0.08, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER)
    return pill


def add_background(slide, style="light"):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, I(0), I(0), I(SLIDE_W), I(SLIDE_H))
    no_line(bg)
    if style == "dark":
        set_gradient(bg, [(0, RGBColor(9, 50, 110)), (0.52, RGBColor(20, 155, 154)), (1, RGBColor(41, 196, 110))], 32)
    else:
        set_gradient(bg, [(0, RGBColor(239, 250, 255)), (0.55, RGBColor(246, 255, 250)), (1, RGBColor(236, 244, 255))], 35)

    # Soft editable blobs create the premium template feel.
    add_shape(slide, MSO_SHAPE.OVAL, -1.1, -0.9, 3.6, 3.6, SKY, 0.55, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, 10.8, 5.2, 3.3, 3.3, MINT, 0.45, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, 9.8, -1.35, 4.0, 4.0, RGBColor(210, 238, 255), 0.65, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, -0.6, 6.4, 2.1, 2.1, PALE_GREEN, 0.5, line=False)


def draw_clock(slide, x, y, s=1, accent=BLUE):
    add_shape(slide, MSO_SHAPE.OVAL, x, y, 0.85 * s, 0.85 * s, WHITE, line=True, line_color=accent)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.36 * s, y + 0.36 * s, 0.13 * s, 0.13 * s, accent, line=False)
    hand1 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 0.43 * s), I(y + 0.43 * s), I(x + 0.43 * s), I(y + 0.18 * s))
    set_line(hand1, accent, 2)
    hand2 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 0.43 * s), I(y + 0.43 * s), I(x + 0.62 * s), I(y + 0.52 * s))
    set_line(hand2, GREEN_DARK, 2)


def draw_phone(slide, x, y, w=1.05, h=1.65, accent=BLUE, app=False):
    body = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, NAVY, line=False)
    screen = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.09, y + 0.14, w - 0.18, h - 0.29, WHITE, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, x + w / 2 - 0.055, y + h - 0.12, 0.11, 0.11, LIGHT_GREY, line=False)
    if app:
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.18, y + 0.25, w - 0.36, 0.22, PALE_BLUE, line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, y + 0.58, w - 0.4, 0.18, MINT, line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, y + 0.84, w - 0.4, 0.18, RGBColor(219, 234, 254), line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, y + 1.10, w - 0.4, 0.18, RGBColor(220, 252, 231), line=False)
        add_shape(slide, MSO_SHAPE.OVAL, x + 0.22, y + 0.28, 0.11, 0.11, accent, line=False)
    else:
        add_shape(slide, MSO_SHAPE.OVAL, x + 0.25, y + 0.34, 0.22, 0.22, accent, line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.54, y + 0.38, 0.28, 0.08, LIGHT_GREY, line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.23, y + 0.77, 0.62, 0.11, MINT, line=False)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.23, y + 1.0, 0.47, 0.1, PALE_BLUE, line=False)
    return body, screen


def draw_food(slide, x, y, s=1):
    add_shape(slide, MSO_SHAPE.OVAL, x, y + 0.45 * s, 1.05 * s, 0.32 * s, WHITE, line=True, line_color=BLUE)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.2 * s, y + 0.5 * s, 0.65 * s, 0.18 * s, ORANGE, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 1.05 * s, y + 0.25 * s, 0.06 * s, 0.62 * s, NAVY, line=False)
    for dx in [1.0, 1.08, 1.16]:
        line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + dx * s), I(y + 0.21 * s), I(x + dx * s), I(y + 0.42 * s))
        set_line(line, NAVY, 1.2)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x - 0.12 * s, y + 0.27 * s, 0.05 * s, 0.62 * s, NAVY, line=False)
    spoon = add_shape(slide, MSO_SHAPE.OVAL, x - 0.18 * s, y + 0.13 * s, 0.17 * s, 0.24 * s, NAVY, line=False)
    return spoon


def draw_student(slide, x, y, s=1, shirt=BLUE, skin=RGBColor(249, 203, 156), hair=NAVY):
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.19 * s, y, 0.38 * s, 0.38 * s, skin, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.16 * s, y - 0.02 * s, 0.42 * s, 0.2 * s, hair, line=False)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.08 * s, y + 0.39 * s, 0.6 * s, 0.74 * s, shirt, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.15 * s, y + 1.08 * s, 0.18 * s, 0.45 * s, DARK_GREY, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.43 * s, y + 1.08 * s, 0.18 * s, 0.45 * s, DARK_GREY, line=False)
    arm1 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 0.1 * s), I(y + 0.52 * s), I(x - 0.1 * s), I(y + 0.85 * s))
    arm2 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 0.66 * s), I(y + 0.52 * s), I(x + 0.9 * s), I(y + 0.82 * s))
    set_line(arm1, skin, 3 * s)
    set_line(arm2, skin, 3 * s)


def draw_campus(slide, x, y, w=2.4, h=1.35):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.16, y + 0.35, w - 0.32, h - 0.35, WHITE, line=True, line_color=RGBColor(191, 219, 254))
    add_shape(slide, MSO_SHAPE.RECTANGLE, x, y + 0.25, w, 0.25, BLUE, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.25, y + 0.14, w - 0.5, 0.16, TEAL, line=False)
    for i in range(4):
        cx = x + 0.43 + i * 0.42
        add_shape(slide, MSO_SHAPE.RECTANGLE, cx, y + 0.58, 0.18, 0.72, RGBColor(219, 234, 254), line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.0, y + 1.28, w, 0.11, NAVY, line=False)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w / 2 - 0.18, y + 0.92, 0.36, 0.47, GREEN, line=False)


def draw_queue_scene(slide, x, y, w=4.4, h=4.2):
    add_card(slide, x, y, w, h, fill=WHITE)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.28, y + 0.35, 1.7, 1.15, PALE_GREEN, line=False)
    add_text(slide, "Food Stall", x + 0.5, y + 0.58, 1.3, 0.3, size=13, color=GREEN_DARK, bold=True, align=PP_ALIGN.CENTER)
    draw_food(slide, x + 0.7, y + 0.9, 0.55)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.28, y + 1.64, 1.7, 0.22, BLUE, line=False)
    for idx, color in enumerate([BLUE, TEAL, GREEN, RGBColor(96, 165, 250)]):
        draw_student(slide, x + 2.25 + idx * 0.42, y + 1.05 + idx * 0.22, 0.55, shirt=color)
    add_text(slide, "Long queue", x + 2.36, y + 0.38, 1.35, 0.3, size=12, color=NAVY, bold=True)
    draw_clock(slide, x + 3.35, y + 0.28, 0.75, GOLD)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.42, y + 2.65, 0.95, 0.45, LIGHT_GREY, line=False)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.55, y + 2.65, 0.95, 0.45, LIGHT_GREY, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.55, y + 3.08, 0.12, 0.45, GREY, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 1.95, y + 3.08, 0.12, 0.45, GREY, line=False)
    add_text(slide, "No seats\navailable", x + 2.65, y + 2.72, 1.35, 0.55, size=12, color=GOLD, bold=True, align=PP_ALIGN.CENTER)
    cross1 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 2.75), I(y + 3.35), I(x + 3.85), I(y + 2.55))
    cross2 = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 2.75), I(y + 2.55), I(x + 3.85), I(y + 3.35))
    set_line(cross1, GOLD, 4)
    set_line(cross2, GOLD, 4)


def draw_icon_badge(slide, x, y, label, kind="phone", fill=PALE_BLUE, accent=BLUE):
    add_shape(slide, MSO_SHAPE.OVAL, x, y, 0.62, 0.62, fill, line=False)
    if kind == "phone":
        draw_phone(slide, x + 0.18, y + 0.09, 0.25, 0.42, accent, app=True)
    elif kind == "queue":
        for i in range(3):
            draw_student(slide, x + 0.13 + 0.12 * i, y + 0.13 + 0.06 * i, 0.18, shirt=accent)
    elif kind == "kiosk":
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, y + 0.12, 0.24, 0.32, NAVY, line=False)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.28, y + 0.43, 0.08, 0.1, NAVY, line=False)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.21, y + 0.53, 0.22, 0.04, NAVY, line=False)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.24, y + 0.18, 0.16, 0.14, fill, line=False)
    elif kind == "pickup":
        draw_food(slide, x + 0.15, y + 0.1, 0.34)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.14, y + 0.49, 0.36, 0.05, accent, line=False)
    add_text(slide, label, x, y + 0.68, 0.7, 0.16, size=7, color=GREY, bold=True, align=PP_ALIGN.CENTER)


def draw_trophy(slide, x, y, s=1):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.18 * s, y, 0.55 * s, 0.55 * s, GOLD, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.03 * s, y + 0.08 * s, 0.28 * s, 0.32 * s, GOLD, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.6 * s, y + 0.08 * s, 0.28 * s, 0.32 * s, GOLD, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.4 * s, y + 0.55 * s, 0.12 * s, 0.26 * s, GOLD, line=False)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.25 * s, y + 0.78 * s, 0.43 * s, 0.13 * s, NAVY, line=False)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + 0.18 * s, y + 0.9 * s, 0.58 * s, 0.08 * s, NAVY, line=False)


def slide_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "dark")
    add_shape(slide, MSO_SHAPE.OVAL, 8.2, 1.0, 3.7, 3.7, WHITE, 0.87, line=False)
    add_shape(slide, MSO_SHAPE.OVAL, 9.9, 3.65, 2.0, 2.0, WHITE, 0.84, line=False)

    add_pill(slide, "ITE SINGAPORE | DESIGN THINKING", 0.8, 0.55, 3.65, 0.38, WHITE, BLUE_DARK, 10, True)
    add_text(slide, "BREAK TIME\nIN CAMPUS", 0.78, 1.35, 6.1, 1.75, size=43, color=WHITE, bold=True, line_spacing=0.85)
    add_text(slide, "Design Thinking - Ideation Phase", 0.84, 3.15, 5.4, 0.42, size=20, color=RGBColor(224, 255, 244), bold=True)

    info = add_card(slide, 0.82, 4.15, 4.82, 1.68, fill=RGBColor(255, 255, 255), line_color=RGBColor(167, 243, 208), shadow=True)
    info.fill.transparency = 0.08
    info_lines = [
        ("Group Name", "__________________"),
        ("Module", "Design Thinking"),
        ("Lecturer", "__________________"),
        ("Date", "23 Jul 2026"),
    ]
    for idx, (label, value) in enumerate(info_lines):
        yy = 4.34 + idx * 0.32
        add_text(slide, label.upper(), 1.08, yy, 1.18, 0.18, size=7.5, color=BLUE_DARK, bold=True)
        add_text(slide, value, 2.25, yy - 0.03, 2.9, 0.23, size=10.5, color=NAVY, bold=True)

    draw_campus(slide, 8.2, 1.25, 3.25, 1.65)
    draw_student(slide, 7.4, 3.28, 1.0, shirt=BLUE)
    draw_student(slide, 10.98, 3.25, 0.82, shirt=GREEN)
    draw_food(slide, 9.0, 4.32, 0.9)
    draw_phone(slide, 10.1, 4.15, 0.78, 1.23, GREEN, app=True)
    draw_clock(slide, 11.45, 1.05, 0.85, WHITE)
    add_text(slide, "Smart campus break solution", 8.25, 5.85, 3.8, 0.35, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Queue tracking  |  Food ordering  |  Seat finder", 7.8, 6.25, 4.7, 0.25, size=9.5, color=RGBColor(225, 255, 246), align=PP_ALIGN.CENTER)


def slide_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_section_title(slide, "Problem Statement", "STAGE: IDEATION")

    add_card(slide, 0.75, 1.55, 5.75, 2.1, fill=WHITE)
    add_text(slide, "Problem Statement", 1.05, 1.83, 3.5, 0.28, size=15, color=BLUE, bold=True)
    add_text(
        slide,
        "Students have limited break time and often waste time deciding what to eat, waiting in long queues, and searching for available seats. This reduces the time they have to eat, relax, and return to class comfortably.",
        1.05,
        2.22,
        4.95,
        0.95,
        size=15,
        color=DARK_GREY,
        line_spacing=1.05,
    )

    add_card(slide, 0.75, 4.1, 5.75, 1.75, fill=RGBColor(240, 253, 244), line_color=RGBColor(134, 239, 172))
    add_text(slide, "How Might We Question", 1.05, 4.35, 4.2, 0.28, size=15, color=GREEN_DARK, bold=True)
    add_text(
        slide,
        "How might we help students make better use of their break time on campus so they can enjoy their meals and return to class on time?",
        1.05,
        4.78,
        4.95,
        0.58,
        size=15,
        color=NAVY,
        bold=True,
        line_spacing=1.05,
    )

    draw_queue_scene(slide, 7.15, 1.52, 4.95, 4.75)


def solution_card(slide, x, y, w, h, member, title, desc, kind, accent):
    add_card(slide, x, y, w, h, fill=WHITE)
    draw_icon_badge(slide, x + 0.26, y + 0.25, "", kind=kind, fill=RGBColor(239, 246, 255), accent=accent)
    add_pill(slide, member, x + 1.05, y + 0.28, 0.96, 0.27, accent, WHITE, size=8)
    add_text(slide, title, x + 1.05, y + 0.72, w - 1.33, 0.42, size=14.5, color=NAVY, bold=True)
    add_text(slide, desc, x + 0.32, y + 1.25, w - 0.64, h - 1.46, size=10.3, color=GREY, line_spacing=1.05)


def slide_solutions(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_section_title(slide, "Group Members' Solutions", "IDEA GENERATION")
    add_text(slide, "Each member proposes a practical solution for improving break time on campus.", 0.7, 1.25, 7.5, 0.3, size=13, color=GREY)

    cards = [
        (
            "Member 1",
            "Campus Break Buddy App",
            "A mobile application that allows students to check queue lengths, pre-order meals, view available seats, and receive notifications when food is ready.",
            "phone",
            BLUE,
        ),
        (
            "Member 2",
            "Smart Queue Display System",
            "Digital displays showing real-time queue lengths for every food stall.",
            "queue",
            TEAL,
        ),
        (
            "Member 3",
            "Self-Service Ordering Kiosk",
            "Touchscreen kiosks allowing students to order food before reaching the stall.",
            "kiosk",
            GREEN,
        ),
        (
            "Member 4",
            "Express Pickup Counter",
            "Dedicated collection counters for students who ordered in advance.",
            "pickup",
            GOLD,
        ),
    ]
    positions = [(0.78, 1.85), (6.75, 1.85), (0.78, 4.35), (6.75, 4.35)]
    for pos, card in zip(positions, cards):
        solution_card(slide, *pos, 5.58, 1.95, *card)


def matrix_cell(slide, text, x, y, w, h, fill, color=NAVY, bold=False, size=9.6, align=PP_ALIGN.CENTER, line_color=RGBColor(220, 234, 245)):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line=True, line_color=line_color)
    add_text(slide, text, x + 0.03, y + 0.07, w - 0.06, h - 0.1, size=size, color=color, bold=bold, align=align, valign=MSO_ANCHOR.MIDDLE)


def slide_matrix(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_section_title(slide, "Selecting the Best Idea", "DECISION MATRIX")

    x0, y0 = 0.68, 1.55
    col_w = [2.65, 1.25, 1.18, 1.18, 1.18, 1.18, 0.82]
    headers = ["Idea", "Problem\nSolving", "Easy to\nImplement", "Cost\nEffective", "User\nFriendly", "Innovation", "Total"]
    cx = x0
    for w, h in zip(col_w, headers):
        matrix_cell(slide, h, cx, y0, w, 0.58, BLUE, WHITE, True, size=8.6)
        cx += w + 0.07

    data = [
        ("Campus Break Buddy App", [5, 5, 4, 5, 5], 24, True),
        ("Smart Queue Display", [4, 4, 4, 4, 3], 19, False),
        ("Self-Service Ordering Kiosk", [4, 3, 2, 4, 4], 17, False),
        ("Express Pickup Counter", [5, 4, 3, 4, 3], 19, False),
    ]
    for row, (idea, scores, total, selected) in enumerate(data):
        y = y0 + 0.75 + row * 0.62
        fill = RGBColor(240, 253, 244) if selected else WHITE
        line = GREEN if selected else RGBColor(220, 234, 245)
        cx = x0
        matrix_cell(slide, idea, cx, y, col_w[0], 0.5, fill, NAVY, selected, size=8.8, align=PP_ALIGN.LEFT, line_color=line)
        cx += col_w[0] + 0.07
        for idx, score in enumerate(scores):
            matrix_cell(slide, str(score), cx, y, col_w[idx + 1], 0.5, fill, GREEN_DARK if selected else DARK_GREY, selected, size=13, line_color=line)
            cx += col_w[idx + 1] + 0.07
        matrix_cell(slide, str(total), cx, y, col_w[-1], 0.5, GREEN if selected else RGBColor(241, 245, 249), WHITE if selected else NAVY, True, size=13, line_color=line)

    add_card(slide, 9.95, 1.62, 2.65, 2.3, fill=CREAM, line_color=RGBColor(253, 186, 116))
    draw_trophy(slide, 10.75, 1.92, 0.9)
    add_text(slide, "Selected\nBest Idea", 10.25, 2.95, 2.05, 0.62, size=18, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=0.9)
    add_pill(slide, "Campus Break Buddy App", 10.12, 3.55, 2.25, 0.34, GREEN, WHITE, size=9)

    add_card(slide, 0.78, 5.2, 11.75, 1.1, fill=WHITE)
    add_text(slide, "Why this idea was selected", 1.05, 5.43, 3.3, 0.25, size=13, color=BLUE, bold=True)
    add_text(
        slide,
        "This solution combines queue tracking, online ordering, seat availability, and notifications into one platform, making it the most effective solution for the identified problem.",
        1.05,
        5.78,
        10.9,
        0.34,
        size=13,
        color=DARK_GREY,
    )


def draw_speech_bubble(slide, text, x, y, w, h, accent=BLUE):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, WHITE, line=True, line_color=RGBColor(191, 219, 254))
    add_text(slide, text, x + 0.08, y + 0.06, w - 0.16, h - 0.1, size=7.8, color=NAVY, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_shape(slide, MSO_SHAPE.OVAL, x + w - 0.18, y + h - 0.07, 0.11, 0.11, accent, line=False)


def story_panel(slide, idx, x, y, w, h, scene, line1, line2, feeling, accent):
    add_card(slide, x, y, w, h, fill=WHITE, shadow=True)
    add_shape(slide, MSO_SHAPE.OVAL, x + 0.12, y + 0.1, 0.34, 0.34, accent, line=False)
    add_text(slide, str(idx), x + 0.12, y + 0.155, 0.34, 0.16, size=9, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    if scene == "class":
        draw_student(slide, x + 0.72, y + 0.42, 0.45, shirt=BLUE)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 1.5, y + 0.35, 0.85, 0.5, PALE_BLUE, line=True, line_color=SKY)
        add_text(slide, "CLASS", x + 1.62, y + 0.52, 0.6, 0.12, size=6.5, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
        draw_clock(slide, x + 2.12, y + 0.95, 0.43, GOLD)
    elif scene == "open-app":
        draw_student(slide, x + 0.62, y + 0.55, 0.42, shirt=GREEN)
        draw_phone(slide, x + 1.65, y + 0.38, 0.58, 0.92, BLUE, app=True)
    elif scene == "queue-check":
        draw_phone(slide, x + 0.43, y + 0.32, 0.72, 1.12, BLUE, app=True)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.45, y + 0.42, 1.05, 0.2, MINT, line=False)
        add_text(slide, "Western: 5 min", x + 1.5, y + 0.46, 0.93, 0.1, size=6.4, color=GREEN_DARK, bold=True, align=PP_ALIGN.CENTER)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.45, y + 0.75, 1.05, 0.2, RGBColor(254, 226, 226), line=False)
        add_text(slide, "Noodles: 18 min", x + 1.5, y + 0.79, 0.93, 0.1, size=6.4, color=RGBColor(185, 28, 28), bold=True, align=PP_ALIGN.CENTER)
    elif scene == "order":
        draw_phone(slide, x + 0.48, y + 0.3, 0.72, 1.12, GREEN, app=True)
        draw_food(slide, x + 1.6, y + 0.6, 0.45)
        add_pill(slide, "ORDER", x + 1.52, y + 1.16, 0.84, 0.22, GREEN, WHITE, size=6.5)
    elif scene == "walk":
        draw_student(slide, x + 0.64, y + 0.5, 0.46, shirt=TEAL)
        draw_campus(slide, x + 1.5, y + 0.56, 0.9, 0.55)
        path = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x + 1.12), I(y + 1.45), I(x + 2.4), I(y + 1.45))
        set_line(path, GREEN, 2.2)
    elif scene == "notification":
        draw_phone(slide, x + 0.43, y + 0.28, 0.72, 1.12, BLUE, app=True)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.35, y + 0.55, 1.15, 0.42, GREEN, line=False)
        add_text(slide, "Your order\nis ready.", x + 1.44, y + 0.62, 0.98, 0.2, size=7, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        draw_student(slide, x + 1.56, y + 1.02, 0.34, shirt=GREEN)
    elif scene == "collect-seat":
        draw_food(slide, x + 0.43, y + 0.5, 0.45)
        draw_student(slide, x + 1.15, y + 0.55, 0.38, shirt=BLUE)
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.98, y + 0.78, 0.48, 0.22, MINT, line=False)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 2.18, y + 0.98, 0.06, 0.38, GREEN_DARK, line=False)
    else:
        draw_student(slide, x + 0.76, y + 0.5, 0.45, shirt=GREEN)
        draw_clock(slide, x + 1.68, y + 0.52, 0.46, GREEN)
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + 2.18, y + 0.58, 0.36, 0.44, PALE_BLUE, line=True, line_color=SKY)
        add_text(slide, "CLASS", x + 2.2, y + 0.74, 0.32, 0.08, size=5, color=BLUE, bold=True, align=PP_ALIGN.CENTER)

    draw_speech_bubble(slide, line1, x + 0.34, y + 1.37, w - 0.68, 0.32, accent)
    add_text(slide, line2, x + 0.26, y + 1.74, w - 0.52, 0.17, size=7.4, color=GREY, align=PP_ALIGN.CENTER)
    add_text(slide, f"Feels: {feeling}", x + 0.26, y + 1.94, w - 0.52, 0.16, size=7.6, color=accent, bold=True, align=PP_ALIGN.CENTER)


def slide_storyboard(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_section_title(slide, "Storyboard", "USER JOURNEY")
    add_text(slide, "How the selected solution helps a student use break time better.", 0.7, 1.18, 6.4, 0.25, size=12.5, color=GREY)

    panels = [
        ("class", '"I only have 40 minutes."', "Student finishes class.", "Worried", BLUE),
        ("open-app", '"Let\'s check the queues."', "Opens Campus Break Buddy App.", "Hopeful", GREEN),
        ("queue-check", '"Western stall: 5-minute wait."', "Checks queue lengths.", "Confident", TEAL),
        ("order", "Places an order.", "Food is ordered before arriving.", "Happy", GOLD),
        ("walk", '"My food will be ready soon."', "Walks towards the canteen.", "Focused", BLUE),
        ("notification", '"Your order is ready."', "Notification appears.", "Excited", GREEN),
        ("collect-seat", "Collects food and finds a seat.", "No queue. No seat search stress.", "Satisfied", TEAL),
        ("return", "Returns before next lesson.", "Finishes eating comfortably.", "Relaxed", GREEN_DARK),
    ]
    w, h = 2.82, 2.12
    xs = [0.58, 3.74, 6.9, 10.06]
    ys = [1.56, 4.56]
    idx = 1
    for row in range(2):
        for col in range(4):
            p = panels[idx - 1]
            story_panel(slide, idx, xs[col], ys[row], w, h, *p)
            idx += 1


def phone_feature(slide, x, y, label, color, width=1.7):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, 0.34, color, line=False)
    add_text(slide, label, x + 0.07, y + 0.09, width - 0.14, 0.12, size=7.6, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


def slide_final_solution(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_section_title(slide, "Final Selected Solution", "APP CONCEPT")

    add_card(slide, 0.86, 1.52, 5.15, 5.25, fill=WHITE)
    draw_phone(slide, 2.15, 1.85, 2.25, 4.32, BLUE, app=False)
    add_text(slide, "Campus Break Buddy", 2.45, 2.14, 1.65, 0.28, size=12.5, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_shape(slide, MSO_SHAPE.OVAL, 2.52, 2.55, 0.28, 0.28, GREEN, line=False)
    add_text(slide, "5 min", 2.95, 2.59, 0.78, 0.12, size=8, color=GREEN_DARK, bold=True)
    phone_feature(slide, 2.48, 2.98, "Queue Tracking", BLUE, 1.56)
    phone_feature(slide, 2.48, 3.46, "Food Ordering", GREEN, 1.56)
    phone_feature(slide, 2.48, 3.94, "Seat Availability", TEAL, 1.56)
    phone_feature(slide, 2.48, 4.42, "Notifications", GOLD, 1.56)
    phone_feature(slide, 2.48, 4.90, "Break Timer", NAVY, 1.56)
    add_text(slide, "Mockup: editable shapes", 1.52, 6.28, 3.82, 0.2, size=9, color=GREY, align=PP_ALIGN.CENTER)

    add_text(slide, "Key Features", 6.65, 1.62, 3.5, 0.36, size=22, color=NAVY, bold=True)
    features = [
        ("Live queue tracking", BLUE),
        ("Online food ordering", GREEN),
        ("Available seat finder", TEAL),
        ("Push notifications", GOLD),
        ("Time-saving solution", BLUE_DARK),
        ("Easy to use", GREEN_DARK),
        ("Suitable for all students", NAVY),
    ]
    for i, (feature, color) in enumerate(features):
        y = 2.18 + i * 0.48
        add_shape(slide, MSO_SHAPE.OVAL, 6.72, y + 0.05, 0.24, 0.24, color, line=False)
        add_text(slide, feature, 7.12, y, 4.1, 0.28, size=13.5, color=DARK_GREY, bold=True)

    add_card(slide, 6.55, 5.95, 5.72, 0.82, fill=RGBColor(240, 253, 244), line_color=RGBColor(134, 239, 172))
    add_text(
        slide,
        "The Campus Break Buddy App is the selected solution because it addresses multiple student pain points during campus break time while remaining practical, user-friendly, and easy to implement.",
        6.83,
        6.12,
        5.16,
        0.36,
        size=11.6,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )


def slide_thank_you(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "dark")
    add_shape(slide, MSO_SHAPE.OVAL, 3.1, 0.8, 7.15, 5.65, WHITE, 0.88, line=False)
    add_text(slide, "THANK YOU", 2.1, 2.34, 9.1, 0.75, size=52, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Questions?", 4.65, 3.25, 4.1, 0.42, size=24, color=RGBColor(221, 255, 242), bold=True, align=PP_ALIGN.CENTER)
    add_pill(slide, "Campus Break Buddy", 5.05, 4.05, 3.2, 0.45, WHITE, BLUE, size=12)
    draw_student(slide, 1.58, 4.58, 0.82, shirt=BLUE)
    draw_student(slide, 10.75, 4.45, 0.82, shirt=GREEN)
    draw_phone(slide, 8.75, 4.5, 0.86, 1.34, GREEN, app=True)
    draw_food(slide, 3.45, 4.8, 0.72)
    draw_clock(slide, 6.21, 5.05, 0.72, WHITE)
    add_text(slide, "Design Thinking - Ideation Phase", 4.2, 5.93, 4.9, 0.25, size=12, color=RGBColor(225, 255, 246), align=PP_ALIGN.CENTER)


def build():
    prs = Presentation()
    prs.slide_width = I(SLIDE_W)
    prs.slide_height = I(SLIDE_H)
    props = prs.core_properties
    props.title = "Break Time in Campus"
    props.subject = "Design Thinking - Ideation Phase"
    props.author = "Cursor Cloud Agent"
    props.comments = "Editable professional PowerPoint presentation generated with python-pptx."

    slide_cover(prs)
    slide_problem(prs)
    slide_solutions(prs)
    slide_matrix(prs)
    slide_storyboard(prs)
    slide_final_solution(prs)
    slide_thank_you(prs)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path)
