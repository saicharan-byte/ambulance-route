"""Morph-powered PPT helpers — dark cards, red accents, minimalist premium design.
Inspired by @placeplate12345 Morph transition template style.
Objects are named with '!!' prefix so PowerPoint Morph can track them across slides.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

# ── Morph-Style Palette (Dark cards, red accents, light bg) ──
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
OFF_WHITE  = RGBColor(0xF5, 0xF5, 0xF5)
LIGHT_GREY = RGBColor(0xEE, 0xEE, 0xEE)
MID_GREY   = RGBColor(0xDD, 0xDD, 0xDD)
CARD_BG    = RGBColor(0x2D, 0x2D, 0x2D)  # Dark charcoal cards
CARD_DARK  = RGBColor(0x1E, 0x1E, 0x1E)  # Darker variant
CARD_MED   = RGBColor(0x3A, 0x3A, 0x3A)  # Medium dark

# Accent Colors
RED        = RGBColor(0xE5, 0x33, 0x35)  # Primary red accent
DEEP_RED   = RGBColor(0xC0, 0x22, 0x24)
SOFT_RED   = RGBColor(0xFF, 0x6B, 0x6B)

# Text colors
TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_GREY  = RGBColor(0xAA, 0xAA, 0xAA)
TEXT_DARK  = RGBColor(0x1A, 0x1A, 0x1A)
TEXT_MED   = RGBColor(0x55, 0x55, 0x55)
TEXT_LIGHT = RGBColor(0x99, 0x99, 0x99)

# Additional accents for variety
BLUE       = RGBColor(0x25, 0x63, 0xEB)
EMERALD    = RGBColor(0x05, 0x96, 0x69)
ROSE       = RGBColor(0xE1, 0x1D, 0x48)
VIOLET     = RGBColor(0x7C, 0x3A, 0xED)
AMBER      = RGBColor(0xD9, 0x77, 0x06)
ORANGE     = RGBColor(0xEA, 0x58, 0x0C)
TEAL       = RGBColor(0x0D, 0x94, 0x88)

# Legacy compat (used for some content coloring)
LIGHT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
LIGHT_MINT = RGBColor(0xEC, 0xFD, 0xF5)
LIGHT_ROSE = RGBColor(0xFF, 0xF1, 0xF2)
LIGHT_PURP = RGBColor(0xF5, 0xF3, 0xFF)
LIGHT_AMBR = RGBColor(0xFF, 0xFB, 0xEB)
CYAN       = RGBColor(0x06, 0xB6, 0xD4)

IMG_DIR = r"c:\PYTHON\AmbulanceRoutingSystem\ppt_generation"


def init():
    p = Presentation()
    p.slide_width = Inches(13.333)
    p.slide_height = Inches(7.5)
    return p


def set_morph_transition(slide):
    """Add Morph transition to a slide via XML manipulation."""
    try:
        sld = slide._element
        transition = sld.makeelement(qn('p:transition'), {'spd': 'slow', 'advClick': '1'})
        sld.append(transition)
    except Exception:
        pass  # Morph requires PowerPoint to render


def name_shape(shape, name):
    """Name a shape for Morph transition tracking.
    Objects with SAME name on consecutive slides will morph into each other.
    Prefix with !! for guaranteed morph matching.
    """
    shape.name = f"!!{name}"


def slide_bg(slide, color=OFF_WHITE):
    """Set solid slide background."""
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def gradient_bg(slide, prs, c1=OFF_WHITE, c2=LIGHT_GREY):
    """Full-slide subtle gradient background."""
    s = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(7.5)
    )
    s.line.fill.background()
    fill = s.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = c1
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = c2
    fill.gradient_stops[1].position = 1.0
    return s


def dark_card(slide, l, t, w, h, morph_name=None, bg=CARD_BG, radius=None):
    """Dark charcoal rounded card — the signature element."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = bg
    s.line.fill.background()
    if radius is not None:
        # Set corner radius via XML
        s.adjustments[0] = radius
    if morph_name:
        name_shape(s, morph_name)
    return s


def red_accent_bar(slide, l, t, w, h=None, morph_name=None):
    """Red accent bar/strip — signature design element."""
    if h is None:
        h = Inches(0.06)
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = RED
    s.line.fill.background()
    if morph_name:
        name_shape(s, morph_name)
    return s


def red_tab(slide, l, t, w, h, text="", sz=11, morph_name=None):
    """Red filled tab/badge with white text."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = RED
    s.line.fill.background()
    if text:
        tf = s.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(sz)
        p.font.color.rgb = TEXT_WHITE
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER
    if morph_name:
        name_shape(s, morph_name)
    return s


def folder_shape(slide, l, t, w, h, morph_name=None, color=CARD_BG):
    """Create a folder-like shape with a tab on top — mimicking the reel style."""
    # Main body
    body = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t + Inches(0.35), w, h - Inches(0.35))
    body.fill.solid()
    body.fill.fore_color.rgb = color
    body.line.fill.background()
    if morph_name:
        name_shape(body, morph_name)
    # Tab
    tab_w = w * 0.35
    tab = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, Emu(int(tab_w)), Inches(0.45))
    tab.fill.solid()
    tab.fill.fore_color.rgb = color
    tab.line.fill.background()
    if morph_name:
        name_shape(tab, f"{morph_name}_tab")
    return body, tab


def white_card_inside(slide, l, t, w, h, morph_name=None):
    """White card that appears inside a dark card — paper inside folder effect."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = WHITE
    s.line.fill.background()
    if morph_name:
        name_shape(s, morph_name)
    return s


def section_title(slide, text, y, color=TEXT_DARK, sz=36, morph_name=None):
    """Big bold section title."""
    tb = txt(slide, Inches(0.8), Inches(y), Inches(12), Inches(0.7),
             text, sz, color, True)
    if morph_name:
        name_shape(tb, morph_name)
    return tb


def subtitle(slide, text, y, sz=16, morph_name=None):
    tb = txt(slide, Inches(0.8), Inches(y), Inches(12), Inches(0.5),
             text, sz, TEXT_MED)
    if morph_name:
        name_shape(tb, morph_name)
    return tb


def txt(slide, l, t, w, h, text, sz=16, clr=TEXT_DARK, bold=False, align=PP_ALIGN.LEFT):
    """Add text and return the textbox shape."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(sz)
    p.font.color.rgb = clr
    p.font.bold = bold
    p.alignment = align
    return tb


def txt_multi(slide, l, t, w, h, lines, sz=14, clr=TEXT_WHITE, line_spacing=1.2):
    """Multiple lines of text in a single textbox."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(sz)
        p.font.color.rgb = clr
        p.space_after = Pt(int(sz * 0.4))
    return tb


def dark_bullets(slide, l, t, w, h, items, sz=13, clr=TEXT_WHITE,
                 title=None, tclr=RED, tsz=18):
    """Bullet list styled for dark cards — white text on dark bg."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    if title:
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(tsz)
        p.font.color.rgb = tclr
        p.font.bold = True
        p.space_after = Pt(14)
    for i, item in enumerate(items):
        if i == 0 and not title:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        if item.startswith(">>"):
            p.text = "     " + item[2:]
            p.font.size = Pt(sz - 1)
            p.font.color.rgb = TEXT_GREY
        elif item == "":
            p.text = ""
            p.font.size = Pt(4)
        else:
            p.text = item
            p.font.size = Pt(sz)
            p.font.color.rgb = clr
        p.space_after = Pt(5)
    return tb


def light_bullets(slide, l, t, w, h, items, sz=13, clr=TEXT_DARK,
                  title=None, tclr=RED, tsz=18):
    """Bullet list for light/white cards."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    if title:
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(tsz)
        p.font.color.rgb = tclr
        p.font.bold = True
        p.space_after = Pt(14)
    for i, item in enumerate(items):
        if i == 0 and not title:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        if item.startswith(">>"):
            p.text = "     " + item[2:]
            p.font.size = Pt(sz - 1)
            p.font.color.rgb = TEXT_LIGHT
        elif item == "":
            p.text = ""
            p.font.size = Pt(4)
        else:
            p.text = item
            p.font.size = Pt(sz)
            p.font.color.rgb = clr
        p.space_after = Pt(5)
    return tb


def icon_circle(slide, l, t, size, color=RED, text="", morph_name=None):
    """Colored circle — acts as icon placeholder or decorative element."""
    s = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, l, t, Inches(size), Inches(size)
    )
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    if text:
        tf = s.text_frame
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(int(size * 18))
        p.font.color.rgb = TEXT_WHITE
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    if morph_name:
        name_shape(s, morph_name)
    return s


def nav_sidebar(slide, items, active_idx=0, l=0, t=0, w=None, h=None):
    """Left navigation sidebar with items — active item highlighted with red.
    This creates the slide outline/menu seen in the reel.
    """
    if w is None:
        w = Inches(2.8)
    if h is None:
        h = Inches(7.5)
    # Sidebar background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    bg.fill.solid()
    bg.fill.fore_color.rgb = CARD_DARK
    bg.line.fill.background()
    name_shape(bg, "nav_sidebar")

    y = Inches(1.8)
    for i, item_text in enumerate(items):
        is_active = (i == active_idx)
        if is_active:
            # Active indicator bar
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, l, y, Inches(0.06), Inches(0.45)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = RED
            bar.line.fill.background()
            name_shape(bar, f"nav_active_{i}")

        item_clr = TEXT_WHITE if is_active else TEXT_GREY
        tb = txt(slide, Emu(int(l) + Inches(0.4).emu), y,
                 Emu(int(w) - Inches(0.6).emu), Inches(0.45),
                 item_text, 13, item_clr, is_active)
        name_shape(tb, f"nav_item_{i}")
        y = Emu(int(y) + Inches(0.55).emu)

    return bg


def page_number(slide, prs, num, total, morph_name="page_num"):
    """Minimal page number in bottom-right."""
    t = txt(slide, Inches(11.5), Inches(7.0), Inches(1.5), Inches(0.4),
            f"{num:02d} / {total:02d}", 12, TEXT_LIGHT, False, PP_ALIGN.RIGHT)
    name_shape(t, morph_name)
    return t


def red_progress_line(slide, prs, num, total, morph_name="progress"):
    """Thin red progress line at the very bottom."""
    full_w = prs.slide_width
    prog_w = int(full_w * num / total)
    # Background line
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(7.42), full_w, Inches(0.08)
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = LIGHT_GREY
    bg.line.fill.background()
    # Progress
    p = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(7.42), prog_w, Inches(0.08)
    )
    p.fill.solid()
    p.fill.fore_color.rgb = RED
    p.line.fill.background()
    name_shape(p, morph_name)
    return p


def img(slide, path, l, t, w, h, morph_name=None):
    """Add image with optional morph name."""
    try:
        pic = slide.shapes.add_picture(path, l, t, w, h)
        if morph_name:
            name_shape(pic, morph_name)
        return pic
    except Exception:
        print(f"  [WARN] Image missing: {path}")
        return None


def decorative_dots(slide, l, t, count=3, spacing=0.18, size=0.08, color=RED):
    """Small decorative dots — adds visual rhythm."""
    for i in range(count):
        d = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Emu(int(l) + int(Inches(spacing * i).emu)),
            t, Inches(size), Inches(size)
        )
        d.fill.solid()
        d.fill.fore_color.rgb = color
        d.line.fill.background()


def diagonal_accent(slide, prs, color=RED, opacity=0.15):
    """Large diagonal accent shape in the background for visual interest."""
    s = slide.shapes.add_shape(
        MSO_SHAPE.PARALLELOGRAM,
        Inches(-2), Inches(-1), Inches(8), Inches(9.5)
    )
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    # Set transparency
    solid_fill = s.fill._fill
    alpha_elem = solid_fill.makeelement(qn('a:alpha'), {'val': str(int(opacity * 100000))})
    solid_fill.find(qn('a:solidFill')).find(qn('a:srgbClr')).append(alpha_elem)
    return s


# ── Legacy compat wrappers ──
def accent_strip(slide, prs, color=RED, y=0, h=0.06):
    red_accent_bar(slide, 0, Inches(y), prs.slide_width, Inches(h))

def card(slide, l, t, w, h, accent=None):
    return dark_card(slide, l, t, w, h, bg=CARD_BG)

def top_card(slide, l, t, w, h, accent=None):
    return dark_card(slide, l, t, w, h, bg=CARD_BG)

def bullets(slide, l, t, w, h, items, sz=14, clr=TEXT_WHITE, title=None, tclr=RED):
    return dark_bullets(slide, l, t, w, h, items, sz, clr, title, tclr)

def pill(slide, l, t, w, text, color=RED):
    return red_tab(slide, l, t, Inches(w) if isinstance(w, (int, float)) else w, Inches(0.38), text)

def footer_bar(slide, prs, num, total, color=RED):
    red_progress_line(slide, prs, num, total)
    page_number(slide, prs, num, total)

def big_number(slide, l, t, number, label, color=RED):
    txt(slide, l, t, Inches(2), Inches(0.6), str(number), 42, color, True, PP_ALIGN.CENTER)
