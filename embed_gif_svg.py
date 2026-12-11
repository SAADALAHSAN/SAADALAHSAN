import base64
import os


DARK_BG = b"\x16\x1b\x22"   # #161b22 (dark card background)
LIGHT_BG = b"\xff\xff\xff"  # #ffffff (light card background)


def _replace_palette_color(data: bytearray, offset: int, count: int, src: bytes, dst: bytes) -> int:
    """Replace exact RGB entries in a GIF color table and return replacement count."""
    replaced = 0
    for i in range(count):
        pos = offset + i * 3
        if bytes(data[pos:pos + 3]) == src:
            data[pos:pos + 3] = dst
            replaced += 1
    return replaced


def recolor_gif_background(gif_bytes: bytes, src: bytes = DARK_BG, dst: bytes = LIGHT_BG) -> bytes:
    """Swap exact background palette entries in a GIF's GCT and all frame LCTs."""
    if gif_bytes[:6] not in (b"GIF87a", b"GIF89a"):
        raise ValueError("Input is not a valid GIF file")

    data = bytearray(gif_bytes)
    packed = data[10]
    pos = 13
    replaced = 0

    if packed & 0x80:
        gct_size = 2 ** ((packed & 0x07) + 1)
        replaced += _replace_palette_color(data, pos, gct_size, src, dst)
        pos += 3 * gct_size

    while pos < len(data):
        block = data[pos]
        if block == 0x21:  # Extension block
            pos += 2
            while pos < len(data):
                sub_len = data[pos]
                pos += 1
                if sub_len == 0:
                    break
                pos += sub_len
        elif block == 0x2C:  # Image Descriptor
            img_packed = data[pos + 9]
            pos += 10
            if img_packed & 0x80:
                lct_size = 2 ** ((img_packed & 0x07) + 1)
                replaced += _replace_palette_color(data, pos, lct_size, src, dst)
                pos += 3 * lct_size
            pos += 1  # LZW minimum code size
            while pos < len(data):
                sub_len = data[pos]
                pos += 1
                if sub_len == 0:
                    break
                pos += sub_len
        elif block == 0x3B:  # Trailer
            break
        else:
            raise ValueError(f"Unexpected GIF block 0x{block:02x} at byte {pos}")

    if replaced == 0:
        raise ValueError(f"Background color {src.hex()} not found in GIF color tables")

    return bytes(data)


def build_svg_cards():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    gif_path = os.path.join(script_dir, "coding_sticker.gif")

    # 1. Dark Mode: 5-frame pixel-art animated GIF blended to #161b22 card background
    with open(gif_path, "rb") as f:
        dark_gif_bytes = f.read()
    dark_b64 = base64.b64encode(dark_gif_bytes).decode("utf-8")
    dark_data_uri = f"data:image/gif;base64,{dark_b64}"

    # 2. Light Mode: 5-frame pixel-art animated GIF with #ffffff background
    light_gif_bytes = recolor_gif_background(dark_gif_bytes, DARK_BG, LIGHT_BG)
    light_gif_path = os.path.join(script_dir, "coding_sticker_light.gif")
    with open(light_gif_path, "wb") as f:
        f.write(light_gif_bytes)

    light_b64 = base64.b64encode(light_gif_bytes).decode("utf-8")
    light_data_uri = f"data:image/gif;base64,{light_b64}"

    print(f"Generated light animated GIF: {light_gif_path} ({len(light_gif_bytes)/1024:.1f} KB)")

    # --- DARK MODE SVG ---
    dark_svg = f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" font-family="ConsolasFallback,Consolas,monospace" width="985px" height="530px" font-size="14.5px">
<style>
@font-face {{
src: local('Consolas'), local('Consolas Bold');
font-family: 'ConsolasFallback';
font-display: swap;
-webkit-size-adjust: 109%;
size-adjust: 109%;
}}
.key {{fill: #ffa657;}}
.value {{fill: #a5d6ff;}}
.addColor {{fill: #3fb950;}}
.delColor {{fill: #f85149;}}
.cc {{fill: #616e7f;}}
text, tspan {{white-space: pre;}}
</style>
<rect width="985px" height="530px" fill="#161b22" rx="15"/>

<!-- Animated Pixel-Art Coding GIF Sticker on Left Side -->
<image href="{dark_data_uri}" xlink:href="{dark_data_uri}" x="25" y="82" width="390" height="390" preserveAspectRatio="xMidYMid meet" />

<!-- Terminal Profile Details on Right Side -->
<text x="415" y="35" fill="#c9d1d9">
<tspan x="415" y="35">saadalahsan</tspan> <tspan class="cc">-————————————————————————————————-—-</tspan>
<tspan x="415" y="58" class="cc">. </tspan><tspan class="key">OS</tspan>:<tspan class="cc"> ...................... </tspan><tspan class="value">Windows 10, Linux</tspan>
<tspan x="415" y="81" class="cc">. </tspan><tspan class="key">Uptime</tspan>:<tspan class="cc"> .................. </tspan><tspan class="value">Learner since day 1</tspan>
<tspan x="415" y="104" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Full-Stack Product Builder</tspan>
<tspan x="415" y="127" class="cc">. </tspan><tspan class="key">Focus</tspan>:<tspan class="cc"> ........... </tspan><tspan class="value">Trading, Web3, AI Automation</tspan>
<tspan x="415" y="150" class="cc">. </tspan><tspan class="key">IDE</tspan>:<tspan class="cc"> ...................... </tspan><tspan class="value">VSCode, Cursor</tspan>
<tspan x="415" y="173" class="cc">. </tspan>
<tspan x="415" y="196" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Programming</tspan>:<tspan class="cc"> .. </tspan><tspan class="value">JS, TS, Python, Rust, C++</tspan>
<tspan x="415" y="219" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Markup</tspan>:<tspan class="cc"> ......... </tspan><tspan class="value">HTML, CSS, JSON, YAML</tspan>
<tspan x="415" y="242" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Real</tspan>:<tspan class="cc"> ..................... </tspan><tspan class="value">Bangla, English</tspan>
<tspan x="415" y="265" class="cc">. </tspan>
<tspan x="415" y="288" class="cc">. </tspan><tspan class="key">Frameworks</tspan>:<tspan class="cc"> ............. </tspan><tspan class="value">React, Next.js, Node.js, Vite</tspan>
<tspan x="415" y="311" class="cc">. </tspan><tspan class="key">Databases</tspan>:<tspan class="cc"> .............. </tspan><tspan class="value">MongoDB, MySQL, Firebase</tspan>
<tspan x="415" y="334" class="cc">. </tspan><tspan class="key">Cloud</tspan>:<tspan class="cc"> ................... </tspan><tspan class="value">AWS, GCP, Azure, Vercel</tspan>
<tspan x="415" y="357" class="cc">. </tspan><tspan class="key">Web3</tspan>:<tspan class="cc"> .... </tspan><tspan class="value">Ethereum, Solana, Polygon, Hardhat</tspan>
<tspan x="415" y="390">- Contact</tspan> <tspan class="cc">-————————————————————————————————-—-</tspan>
<tspan x="415" y="413" class="cc">. </tspan><tspan class="key">Email</tspan>:<tspan class="cc"> .................. </tspan><tspan class="value">saadalahsanmain@gmail.com</tspan>
<tspan x="415" y="436" class="cc">. </tspan><tspan class="key">LinkedIn</tspan>:<tspan class="cc"> ........................ </tspan><tspan class="value">saadalahsan</tspan>
<tspan x="415" y="459" class="cc">. </tspan><tspan class="key">X/Twitter</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">@SaadAl_Ahsan</tspan>
<tspan x="415" y="482" class="cc">. </tspan><tspan class="key">Discord</tspan>:<tspan class="cc"> .......................... </tspan><tspan class="value">shopnil</tspan>
</text>
</svg>
"""

    # --- LIGHT MODE SVG ---
    # Pure white card background. Animated pixel-art character with NO black box.
    light_svg = f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" font-family="ConsolasFallback,Consolas,monospace" width="985px" height="530px" font-size="14.5px">
<style>
@font-face {{
src: local('Consolas'), local('Consolas Bold');
font-family: 'ConsolasFallback';
font-display: swap;
-webkit-size-adjust: 109%;
size-adjust: 109%;
}}
/* GitHub Light Mode High-Contrast Colors */
.key {{fill: #bc4c00;}}
.value {{fill: #0969da;}}
.addColor {{fill: #1a7f37;}}
.delColor {{fill: #cf222e;}}
.cc {{fill: #57606a;}}
text, tspan {{white-space: pre;}}
</style>

<!-- Light Mode Card Background with subtle GitHub border -->
<rect width="985px" height="530px" fill="#ffffff" stroke="#d0d7de" stroke-width="2" rx="15"/>

<!-- Animated Pixel-Art Coding Character (Seamless on white) -->
<image href="{light_data_uri}" xlink:href="{light_data_uri}" x="25" y="82" width="390" height="390" preserveAspectRatio="xMidYMid meet" />

<!-- Terminal Profile Details on Right Side -->
<text x="415" y="35" fill="#24292f">
<tspan x="415" y="35">saadalahsan</tspan> <tspan class="cc">-————————————————————————————————-—-</tspan>
<tspan x="415" y="58" class="cc">. </tspan><tspan class="key">OS</tspan>:<tspan class="cc"> ...................... </tspan><tspan class="value">Windows 10, Linux</tspan>
<tspan x="415" y="81" class="cc">. </tspan><tspan class="key">Uptime</tspan>:<tspan class="cc"> .................. </tspan><tspan class="value">Learner since day 1</tspan>
<tspan x="415" y="104" class="cc">. </tspan><tspan class="key">Role</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">Full-Stack Product Builder</tspan>
<tspan x="415" y="127" class="cc">. </tspan><tspan class="key">Focus</tspan>:<tspan class="cc"> ........... </tspan><tspan class="value">Trading, Web3, AI Automation</tspan>
<tspan x="415" y="150" class="cc">. </tspan><tspan class="key">IDE</tspan>:<tspan class="cc"> ...................... </tspan><tspan class="value">VSCode, Cursor</tspan>
<tspan x="415" y="173" class="cc">. </tspan>
<tspan x="415" y="196" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Programming</tspan>:<tspan class="cc"> .. </tspan><tspan class="value">JS, TS, Python, Rust, C++</tspan>
<tspan x="415" y="219" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Markup</tspan>:<tspan class="cc"> ......... </tspan><tspan class="value">HTML, CSS, JSON, YAML</tspan>
<tspan x="415" y="242" class="cc">. </tspan><tspan class="key">Languages</tspan>.<tspan class="key">Real</tspan>:<tspan class="cc"> ..................... </tspan><tspan class="value">Bangla, English</tspan>
<tspan x="415" y="265" class="cc">. </tspan>
<tspan x="415" y="288" class="cc">. </tspan><tspan class="key">Frameworks</tspan>:<tspan class="cc"> ............. </tspan><tspan class="value">React, Next.js, Node.js, Vite</tspan>
<tspan x="415" y="311" class="cc">. </tspan><tspan class="key">Databases</tspan>:<tspan class="cc"> .............. </tspan><tspan class="value">MongoDB, MySQL, Firebase</tspan>
<tspan x="415" y="334" class="cc">. </tspan><tspan class="key">Cloud</tspan>:<tspan class="cc"> ................... </tspan><tspan class="value">AWS, GCP, Azure, Vercel</tspan>
<tspan x="415" y="357" class="cc">. </tspan><tspan class="key">Web3</tspan>:<tspan class="cc"> .... </tspan><tspan class="value">Ethereum, Solana, Polygon, Hardhat</tspan>
<tspan x="415" y="390">- Contact</tspan> <tspan class="cc">-————————————————————————————————-—-</tspan>
<tspan x="415" y="413" class="cc">. </tspan><tspan class="key">Email</tspan>:<tspan class="cc"> .................. </tspan><tspan class="value">saadalahsanmain@gmail.com</tspan>
<tspan x="415" y="436" class="cc">. </tspan><tspan class="key">LinkedIn</tspan>:<tspan class="cc"> ........................ </tspan><tspan class="value">saadalahsan</tspan>
<tspan x="415" y="459" class="cc">. </tspan><tspan class="key">X/Twitter</tspan>:<tspan class="cc"> .................... </tspan><tspan class="value">@SaadAl_Ahsan</tspan>
<tspan x="415" y="482" class="cc">. </tspan><tspan class="key">Discord</tspan>:<tspan class="cc"> .......................... </tspan><tspan class="value">shopnil</tspan>
</text>
</svg>
"""

    dark_targets = (
        "profile_card.svg",
        "profile_card_v2.svg",
        "dark_mode.svg",
    )
    light_targets = (
        "profile_card_light.svg",
        "profile_card_light_v3.svg",
        "profile_card_light_v4.svg",
        "profile_card_light_v5.svg",
        "profile_card_light_v6.svg",
        "profile_card_light_v7.svg",
        "profile_card_light_v8.svg",
    )

    for name in dark_targets:
        with open(os.path.join(script_dir, name), "w", encoding="utf-8") as f:
            f.write(dark_svg)
    for name in light_targets:
        with open(os.path.join(script_dir, name), "w", encoding="utf-8") as f:
            f.write(light_svg)
    print("SVGs successfully generated! profile_card_v2.svg and profile_card_light_v8.svg written.")


if __name__ == "__main__":
    build_svg_cards()
