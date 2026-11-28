"""Create original simulated imaging and volume-shaded microscopy plates."""
from common import PUBLIC, use_virtualenv

use_virtualenv()
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DEST = PUBLIC / "images"
DEST.mkdir(parents=True, exist_ok=True)


def noise(rng, grid, size):
    values = rng.integers(0, 256, (grid, grid), dtype=np.uint8)
    image = Image.fromarray(values).resize((size, size), Image.Resampling.BICUBIC)
    return np.asarray(image, dtype=np.float32) / 255 - .5


def cell(name, size, seed, abnormal=False):
    """Ray-intersect a wavy membrane and a shaded nucleus in orthographic view."""
    rng = np.random.default_rng(seed)
    line = np.linspace(-1.16, 1.16, size, dtype=np.float32)
    x, y = np.meshgrid(line, line)
    angle = np.arctan2(y, x)
    radius = 1 + (.10 if abnormal else .055) * np.sin(5 * angle + 1)
    radius += .038 * np.cos(9 * angle) + .021 * np.sin(17 * angle)
    r = np.sqrt((x * 1.03) ** 2 + (y * .96) ** 2) / radius
    z = np.sqrt(np.maximum(0, 1 - r * r))
    broad = noise(rng, 15, size)
    fine = noise(rng, 65, size)
    pores = noise(rng, 145, size)
    dd_y, dd_x = np.gradient(z + .026 * broad + .009 * fine)
    scale = size / 2.32
    norm = np.sqrt(1 + (dd_x * scale) ** 2 + (dd_y * scale) ** 2)
    key = np.maximum(0, (.4 * dd_x * scale + .6 * dd_y * scale + .75) / norm)
    rim = r ** 5 * np.clip(.52 + .44 * np.cos(angle + 2.2), .07, 1)
    opposite = r ** 6 * np.clip(.43 + .4 * np.cos(angle - .88), 0, 1)
    nx, ny = x + .11, y + .066
    nucleus = np.sqrt((nx * .93) ** 2 + (ny * 1.19) ** 2)
    n_r = (.46 if abnormal else .38) + .02 * np.sin(5 * np.arctan2(ny, nx)) + .05 * broad
    n_fill = np.clip((n_r - nucleus) * 27, 0, 1)
    n_rim = np.exp(-((nucleus - n_r) / .045) ** 2) * .24
    n_core = np.exp(-((nx + .04) ** 2 + (ny + .01) ** 2) / .019)
    organelles = np.zeros_like(x)
    for _ in range(42):
        ox, oy = rng.uniform(-.82, .82, 2)
        if np.hypot(ox, oy) > .88 or np.hypot(ox + .11, oy + .07) < .38:
            continue
        width = rng.uniform(.021, .064)
        distance = ((x - ox) * 1.15 + .28 * (y - oy)) ** 2 + ((y - oy) * .65) ** 2
        organelles += .16 * np.exp(-distance / width**2)
    tissue = (.32 + .31 * key + .34 * broad + .25 * fine + .08 * pores)
    tissue += .40 * organelles + .39 * rim + .10 * opposite
    interior = (.28 + .32 * key + .52 * broad + .34 * fine + .11 * n_core + n_rim)
    base = np.array((.71, .31, .32) if abnormal else (.19, .55, .65))
    nuclear = np.array((.64, .36, .55) if abnormal else (.42, .45, .72))
    rgb = tissue[..., None] * base * (1 - n_fill[..., None]) + interior[..., None] * nuclear * n_fill[..., None]
    rgb += rim[..., None] * np.array((.17, .18, .18)) + opposite[..., None] * np.array((.05, .08, .11))
    specular = np.maximum(0, (.21 * dd_x * scale + .36 * dd_y * scale + .9) / norm) ** 22
    rgb += (specular * (.055 + .16 * np.maximum(0, fine)))[..., None]
    alpha = np.clip((1 - r) * 115, 0, 1) * (.91 + .09 * r)
    rgba = np.dstack((np.clip(rgb * 1.34, 0, 1), alpha))
    frame = Image.fromarray(np.uint8(rgba * 255), "RGBA")
    frame.save(DEST / (name + ".webp"), quality=92, method=5)
    if name == "cell-0":
        frame.filter(ImageFilter.GaussianBlur(11)).resize((300, 300)).save(DEST / "cell-soft.webp", quality=86)


def mammogram(index, finding=False):
    """Fictional CC-view radiograph phantom. No clinical-image inputs."""
    size = 880
    rng = np.random.default_rng(1901 + index)
    line = np.linspace(0, 1, size, dtype=np.float32)
    x, y = np.meshgrid(line, line)
    xx = x - .075
    yy = y - (.48 + .045 * np.sin(3.8 * x + index))
    rr = np.sqrt((xx / .812) ** 2 + (yy / (.465 - .055 * xx)) ** 2)
    mask = np.clip((1 - rr) * 165, 0, 1) * np.clip(xx * 120, 0, 1)
    thick = np.sqrt(np.maximum(1 - rr**2, 0))
    background = .105 + .24 * thick + .10 * np.exp(-3 * xx)
    structure = (noise(rng, 10, size) * .14 + noise(rng, 34, size) * .06
                 + noise(rng, 95, size) * .04)
    strokes = Image.new("L", (size, size))
    draw = ImageDraw.Draw(strokes)
    for _ in range(235):
        tail = rng.uniform(.13, .86)
        head = rng.uniform(.46, .57)
        scale = rng.uniform(.35, .93)
        v = np.linspace(rng.uniform(.0, .69), rng.uniform(.80, 1.0), 34)
        xline = .09 + v * scale
        yline = tail + (head - tail) * v ** rng.uniform(.5, 2.8)
        yline += .025 * np.sin(v * rng.uniform(8, 28) + tail * 37) * np.sin(v * np.pi)
        draw.line(list(zip(xline * size, yline * size)), fill=int(rng.integers(20, 160)), width=int(rng.integers(1, 7)))
    fibers = np.asarray(strokes.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32) / 255
    density = np.zeros_like(x)
    for _ in range(48):
        ox, oy = rng.normal(.38, .18), rng.normal(.50, .17)
        wx, wy = rng.uniform(.018, .14), rng.uniform(.022, .10)
        density += rng.uniform(.014, .075) * np.exp(-(((x - ox) / wx)**2 + ((y - oy) / wy)**2))
    breast = background + density * (.75 + structure * 4) + fibers * .39 + structure
    breast += .12 * np.exp(-((rr - .989) / .012) ** 2)
    if finding:
        lx, ly = x - .59, y - .475
        lesion_r = np.hypot(lx, ly)
        lesion_theta = np.arctan2(ly, lx)
        breast += .18 * np.exp(-((lx / .029)**2 + (ly / .027)**2))
        breast += .065 * np.maximum(0, np.cos(13 * lesion_theta + 1))**7 * np.exp(-lesion_r / .038)
    background_noise = rng.normal(0, .007, (size, size))
    gray = np.clip((breast + background_noise) * mask + .017, 0, .95)
    Image.fromarray(np.uint8(gray * 255), "L").save(DEST / f"scan-{index}.webp", quality=94)


for i in range(3):
    cell(f"cell-{i}", 660, 932 + i)
for i in range(2):
    cell(f"abnormal-{i}", 660, 312 + i, abnormal=True)
for i in range(4):
    mammogram(i, finding=i == 1)
print("Generated 10 original microscopy and mammography assets.")
