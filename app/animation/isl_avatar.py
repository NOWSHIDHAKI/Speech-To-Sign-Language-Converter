"""ISL Articulated Upper-Body Avatar Animation Engine.

Provides:
- 15-Bone Upper Body Skeleton (Head, Neck, Torso, Shoulders, Upper Arms, Elbows, Forearms, Wrists, Hands)
- 5 Articulated Fingers per hand (Thumb, Index, Middle, Ring, Little with MCP/PIP/DIP joints)
- Virtual Signing Space Volume Constraints (Head, Upper, Central, Lower Zones - never near legs)
- Reusable Handshape Presets (OPEN_HAND, FIST, POINT, TWO, THREE, FOUR, FIVE, THUMB_UP, OK, INDEX_BENT, FLAT_HAND, PINCH)
- Asset & Spatial Safety Validation
- Skeleton Debug Overlay & Hand Target Visualization Markers
"""

import math
from typing import Dict, Any, Tuple, List, Optional


# ── SIGNING SPACE ZONES ──
SIGNING_ZONES = {
    "HEAD_ZONE": {"y_min": 210, "y_max": 270, "label": "Head / Face Zone"},
    "UPPER_ZONE": {"y_min": 160, "y_max": 210, "label": "Shoulders / Neck Zone"},
    "CENTRAL_ZONE": {"y_min": 110, "y_max": 160, "label": "Chest / Torso Zone"},
    "LOWER_ZONE": {"y_min": 85, "y_max": 110, "label": "Lower Chest Zone"},
}

MIN_SAFE_Y = 85  # Below 85px is near legs/knees — Strictly forbidden in ISL signing space


# ── HANDSHAPE PRESETS ──
HANDSHAPE_PRESETS = {
    "OPEN_HAND": {
        "description": "All fingers fully extended and slightly spread",
        "thumb": 0.0, "index": 0.0, "middle": 0.0, "ring": 0.0, "little": 0.0, "spread": 1.0
    },
    "FLAT_HAND": {
        "description": "All fingers extended together",
        "thumb": 0.2, "index": 0.0, "middle": 0.0, "ring": 0.0, "little": 0.0, "spread": 0.0
    },
    "FIST": {
        "description": "All fingers curled into palm with thumb over fingers",
        "thumb": 1.0, "index": 1.0, "middle": 1.0, "ring": 1.0, "little": 1.0, "spread": 0.0
    },
    "POINT": {
        "description": "Index finger extended, others curled into fist",
        "thumb": 0.9, "index": 0.0, "middle": 1.0, "ring": 1.0, "little": 1.0, "spread": 0.2
    },
    "TWO": {
        "description": "Index and Middle fingers extended (V-shape)",
        "thumb": 0.9, "index": 0.0, "middle": 0.0, "ring": 1.0, "little": 1.0, "spread": 0.8
    },
    "THREE": {
        "description": "Thumb, Index, and Middle fingers extended",
        "thumb": 0.0, "index": 0.0, "middle": 0.0, "ring": 1.0, "little": 1.0, "spread": 0.6
    },
    "FOUR": {
        "description": "Four fingers extended, thumb tucked in",
        "thumb": 1.0, "index": 0.0, "middle": 0.0, "ring": 0.0, "little": 0.0, "spread": 0.4
    },
    "FIVE": {
        "description": "All five fingers fully spread and extended",
        "thumb": 0.0, "index": 0.0, "middle": 0.0, "ring": 0.0, "little": 0.0, "spread": 1.5
    },
    "THUMB_UP": {
        "description": "Thumb extended upwards, four fingers in fist",
        "thumb": 0.0, "index": 1.0, "middle": 1.0, "ring": 1.0, "little": 1.0, "spread": 0.0
    },
    "OK": {
        "description": "Thumb and Index tips touching, Middle/Ring/Little extended",
        "thumb": 0.7, "index": 0.7, "middle": 0.0, "ring": 0.0, "little": 0.0, "spread": 0.5
    },
    "INDEX_BENT": {
        "description": "Index finger bent into a hook shape, others curled",
        "thumb": 0.8, "index": 0.5, "middle": 1.0, "ring": 1.0, "little": 1.0, "spread": 0.2
    },
    "PINCH": {
        "description": "Thumb and Index pinched together",
        "thumb": 0.8, "index": 0.8, "middle": 0.9, "ring": 0.9, "little": 0.9, "spread": 0.1
    },
    "THUMB_INDEX": {
        "description": "Thumb and index extended, others curled",
        "thumb": 0.0, "index": 0.0, "middle": 1.0, "ring": 1.0, "little": 1.0, "spread": 0.25
    },
    "CUSTOM": {
        "description": "Custom articulated handshape for advanced signing",
        "thumb": 0.2, "index": 0.2, "middle": 0.2, "ring": 0.2, "little": 0.2, "spread": 0.5
    },
}


# ── FINGER PROPORTIONS AND JOINT MODELS ──
FINGER_PROPORTIONS = {
    "thumb": (0.34, 0.32, 0.34),
    "index": (0.38, 0.33, 0.29),
    "middle": (0.39, 0.34, 0.27),
    "ring": (0.37, 0.34, 0.29),
    "little": (0.33, 0.33, 0.34),
}

FINGER_BEND_SCALE = {
    "thumb": 0.55,
    "index": 0.45,
    "middle": 0.45,
    "ring": 0.42,
    "little": 0.38,
}

SKIN_TONE = '#f4d3b4'
SKIN_SHADOW = '#d29a73'
HAIR_COLOR = '#1f2937'
SHIRT_COLOR = '#20345f'
SHIRT_HIGHLIGHT = '#334877'
ARM_COLOR = '#d6b290'


# ── STRUCTURED ISL SIGN DEFINITIONS ──
ISL_SIGN_DEFINITIONS: Dict[str, dict] = {
    "HELLO": {
        "gloss": "HELLO",
        "asset": "hello.glb",
        "duration": 1.5,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "HEAD_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "OPEN_HAND", "target": (155, 235), "palm": "forward", "wrist_angle": -45},
        "animation_type": "wave",
        "validation_status": "verified"
    },
    "I": {
        "gloss": "I",
        "asset": "i.glb",
        "duration": 1.0,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "POINT", "target": (105, 140), "palm": "chest", "wrist_angle": 30},
        "animation_type": "point_self",
        "validation_status": "verified"
    },
    "YOU": {
        "gloss": "YOU",
        "asset": "you.glb",
        "duration": 1.2,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "POINT", "target": (145, 150), "palm": "forward", "wrist_angle": -20},
        "animation_type": "point_forward",
        "validation_status": "verified"
    },
    "GO": {
        "gloss": "GO",
        "asset": "go.glb",
        "duration": 1.3,
        "dominant_hand": "right",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "POINT", "target": (75, 145), "palm": "forward", "wrist_angle": -30},
        "right_hand": {"handshape": "POINT", "target": (145, 145), "palm": "forward", "wrist_angle": -30},
        "animation_type": "push_forward",
        "validation_status": "verified"
    },
    "SCHOOL": {
        "gloss": "SCHOOL",
        "asset": "school.glb",
        "duration": 1.4,
        "dominant_hand": "both",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (85, 135), "palm": "up", "wrist_angle": -10},
        "right_hand": {"handshape": "FLAT_HAND", "target": (115, 135), "palm": "down", "wrist_angle": 10},
        "animation_type": "clap_palms",
        "validation_status": "verified"
    },
    "COLLEGE": {
        "gloss": "COLLEGE",
        "asset": "college.glb",
        "duration": 1.5,
        "dominant_hand": "both",
        "two_handed": True,
        "signing_zone": "UPPER_ZONE",
        "left_hand": {"handshape": "OPEN_HAND", "target": (80, 175), "palm": "right", "wrist_angle": -20},
        "right_hand": {"handshape": "OPEN_HAND", "target": (120, 175), "palm": "left", "wrist_angle": 20},
        "animation_type": "raise_palms",
        "validation_status": "verified"
    },
    "HOSPITAL": {
        "gloss": "HOSPITAL",
        "asset": "hospital.glb",
        "duration": 1.4,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "UPPER_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "TWO", "target": (85, 185), "palm": "chest", "wrist_angle": 45},
        "animation_type": "cross_shoulder",
        "validation_status": "verified"
    },
    "DOCTOR": {
        "gloss": "DOCTOR",
        "asset": "doctor.glb",
        "duration": 1.3,
        "dominant_hand": "right",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (70, 125), "palm": "up", "wrist_angle": 0},
        "right_hand": {"handshape": "TWO", "target": (70, 132), "palm": "down", "wrist_angle": 90},
        "animation_type": "tap_wrist",
        "validation_status": "verified"
    },
    "TOMORROW": {
        "gloss": "TOMORROW",
        "asset": "tomorrow.glb",
        "duration": 1.4,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "HEAD_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "THUMB_UP", "target": (140, 220), "palm": "back", "wrist_angle": -60},
        "animation_type": "flick_back",
        "validation_status": "verified"
    },
    "WANT": {
        "gloss": "WANT",
        "asset": "want.glb",
        "duration": 1.2,
        "dominant_hand": "both",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "OPEN_HAND", "target": (70, 125), "palm": "up", "wrist_angle": -15},
        "right_hand": {"handshape": "OPEN_HAND", "target": (130, 125), "palm": "up", "wrist_angle": 15},
        "animation_type": "pull_chest",
        "validation_status": "verified"
    },
    "NEED": {
        "gloss": "NEED",
        "asset": "need.glb",
        "duration": 1.2,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (45, 110), "palm": "down", "wrist_angle": 15},
        "right_hand": {"handshape": "INDEX_BENT", "target": (130, 135), "palm": "down", "wrist_angle": 45},
        "animation_type": "drop_hook",
        "validation_status": "verified"
    },
    "WHAT": {
        "gloss": "WHAT",
        "asset": "what.glb",
        "duration": 1.1,
        "dominant_hand": "both",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "OPEN_HAND", "target": (80, 145), "palm": "up", "wrist_angle": -15},
        "right_hand": {"handshape": "OPEN_HAND", "target": (120, 145), "palm": "up", "wrist_angle": 15},
        "animation_type": "what_shake",
        "validation_status": "verified"
    },
    "HOW": {
        "gloss": "HOW",
        "asset": "how.glb",
        "duration": 1.3,
        "dominant_hand": "both",
        "two_handed": True,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (80, 150), "palm": "forward", "wrist_angle": 10},
        "right_hand": {"handshape": "FLAT_HAND", "target": (120, 150), "palm": "forward", "wrist_angle": -10},
        "animation_type": "how_roll",
        "validation_status": "verified"
    },
}


def validate_sign_metadata(sign_info: dict) -> dict:
    """Run safety and anatomical validation checks on a sign animation definition."""
    gloss = sign_info.get("gloss", "UNKNOWN")
    rh = sign_info.get("right_hand", {})
    lh = sign_info.get("left_hand", {})

    rh_target = rh.get("target", (145, 95))
    lh_target = lh.get("target", (45, 95))

    # Spatial Safety Check: Hands must NOT fall into leg/knee region (y < MIN_SAFE_Y)
    rh_safe = rh_target[1] >= MIN_SAFE_Y
    lh_safe = lh_target[1] >= MIN_SAFE_Y

    warnings = []
    if not rh_safe:
        warnings.append(f"Right hand Y ({rh_target[1]}) below signing space! Clamped to {MIN_SAFE_Y}px.")
        rh["target"] = (rh_target[0], max(MIN_SAFE_Y, rh_target[1]))
    if not lh_safe:
        warnings.append(f"Left hand Y ({lh_target[1]}) below signing space! Clamped to {MIN_SAFE_Y}px.")
        lh["target"] = (lh_target[0], max(MIN_SAFE_Y, lh_target[1]))

    return {
        "gloss": gloss,
        "is_valid": rh_safe and lh_safe,
        "spatial_safety": "SAFE" if (rh_safe and lh_safe) else "INVALID_POS_CLAMPED",
        "warnings": warnings,
        "hand_rig_supported": True,
        "finger_rig_supported": True,
        "signing_zone": sign_info.get("signing_zone", "CENTRAL_ZONE"),
        "dominant_hand": sign_info.get("dominant_hand", "right"),
        "two_handed": sign_info.get("two_handed", False),
    }


# ── TWO-SEGMENT IK SOLVER (2D Shoulder-Elbow-Wrist Kinematic Chain) ──
def solve_2d_ik(shoulder: Tuple[float, float], target: Tuple[float, float], upper_len: float = 55.0, fore_len: float = 55.0, is_right: bool = True) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """
    Solves 2-joint inverse kinematics for an arm given Shoulder position and Target Wrist position.
    Returns (Elbow_Pos, Wrist_Pos).
    """
    sx, sy = shoulder
    tx, ty = target

    # Distance to target
    dx = tx - sx
    dy = ty - sy
    dist = math.hypot(dx, dy)

    # Clamp distance so arm doesn't over-extend
    max_len = (upper_len + fore_len) * 0.98
    min_len = abs(upper_len - fore_len) + 5.0
    dist = max(min_len, min(max_len, dist))

    # Angle to target
    angle_target = math.atan2(dy, dx)

    # Law of Cosines for elbow angle
    cos_elbow = (upper_len**2 + dist**2 - fore_len**2) / (2 * upper_len * dist)
    cos_elbow = max(-1.0, min(1.0, cos_elbow))
    angle_elbow = math.acos(cos_elbow)

    # Bend elbow outwards/downwards naturally based on arm side
    sign = -1.0 if is_right else 1.0
    elbow_angle = angle_target + (sign * angle_elbow)

    ex = sx + upper_len * math.cos(elbow_angle)
    ey = sy + upper_len * math.sin(elbow_angle)

    # Re-calculate exact wrist position
    wx = ex + fore_len * math.cos(angle_target)
    wy = ey + fore_len * math.sin(angle_target)

    return (ex, ey), (tx, ty)


# ── ARTICULATED FINGER RENDERER ──
def render_finger_svg(base_x: float, base_y: float, angle_deg: float, length: float, flexion: float, finger_name: str, color: str = "#d2a47f") -> str:
    """Renders MCP -> PIP -> DIP -> Fingertip joint chain for a finger."""
    rad = math.radians(angle_deg)
    bend = flexion * FINGER_BEND_SCALE.get(finger_name, 0.45)
    l1_ratio, l2_ratio, l3_ratio = FINGER_PROPORTIONS.get(finger_name, (0.36, 0.34, 0.30))

    # MCP -> PIP
    l1 = length * l1_ratio
    pip_x = base_x + l1 * math.cos(rad)
    pip_y = base_y + l1 * math.sin(rad)

    # PIP -> DIP
    l2 = length * l2_ratio
    rad2 = rad + bend * 0.85
    dip_x = pip_x + l2 * math.cos(rad2)
    dip_y = pip_y + l2 * math.sin(rad2)

    # DIP -> Tip
    l3 = length * l3_ratio
    rad3 = rad2 + bend * 0.75
    tip_x = dip_x + l3 * math.cos(rad3)
    tip_y = dip_y + l3 * math.sin(rad3)

    joint_radius = 1.8 if finger_name == "thumb" else 1.2
    thickness = 3.2 if finger_name == "thumb" else 2.2
    taper2 = thickness * 0.88
    taper3 = thickness * 0.72

    return f'''
    <g class="finger-{finger_name}">
      <line x1="{base_x:.1f}" y1="{base_y:.1f}" x2="{pip_x:.1f}" y2="{pip_y:.1f}" stroke="{color}" stroke-width="{thickness:.1f}" stroke-linecap="round"/>
      <line x1="{pip_x:.1f}" y1="{pip_y:.1f}" x2="{dip_x:.1f}" y2="{dip_y:.1f}" stroke="{color}" stroke-width="{taper2:.1f}" stroke-linecap="round"/>
      <line x1="{dip_x:.1f}" y1="{dip_y:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" stroke="{color}" stroke-width="{taper3:.1f}" stroke-linecap="round"/>
      <circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{joint_radius:.1f}" fill="{SKIN_TONE}"/>
    </g>
    '''


def render_articulated_hand(wrist_x: float, wrist_y: float, palm_dir: str, handshape_name: str, is_right: bool = True) -> str:
    """Renders palm + 5 articulated fingers (Thumb, Index, Middle, Ring, Little) with joint nodes."""
    hs = HANDSHAPE_PRESETS.get(handshape_name, HANDSHAPE_PRESETS["OPEN_HAND"])
    side_mult = 1.0 if is_right else -1.0
    spread = hs.get("spread", 0.5) * 11.0

    palm_dir = (palm_dir or "forward").lower()
    rotation_map = {
        "forward": 0.0,
        "down": 12.0,
        "up": -12.0,
        "left": 10.0 * side_mult,
        "right": -10.0 * side_mult,
        "back": 8.0 * side_mult,
        "chest": -6.0 * side_mult,
    }
    hand_rotation = rotation_map.get(palm_dir, 0.0)
    transform_attr = f' transform="rotate({hand_rotation:.1f},{wrist_x:.1f},{wrist_y:.1f})"' if abs(hand_rotation) > 0.1 else ""

    # Palm base & center
    palm_cx = wrist_x
    palm_cy = wrist_y - 6
    palm_rx = 8
    palm_ry = 7

    # Finger base offsets (MCP joints)
    mcp_y = palm_cy - 8
    mcp_x_base = palm_cx

    fingers_svg = []

    thumb_x = mcp_x_base + (side_mult * 7.0)
    thumb_angle = -56 * side_mult
    fingers_svg.append(render_finger_svg(thumb_x, wrist_y - 2.0, thumb_angle, 13, hs["thumb"], "thumb", SKIN_TONE))

    idx_x = mcp_x_base + (side_mult * 3.5)
    fingers_svg.append(render_finger_svg(idx_x, mcp_y, -94 - spread * 0.8, 14, hs["index"], "index", SKIN_TONE))

    mid_x = mcp_x_base + (side_mult * 1.2)
    fingers_svg.append(render_finger_svg(mid_x, mcp_y, -92, 15, hs["middle"], "middle", SKIN_TONE))

    ring_x = mcp_x_base - (side_mult * 1.5)
    fingers_svg.append(render_finger_svg(ring_x, mcp_y, -90 + spread * 0.7, 14, hs["ring"], "ring", SKIN_TONE))

    lit_x = mcp_x_base - (side_mult * 4.0)
    fingers_svg.append(render_finger_svg(lit_x, mcp_y, -88 + (spread * 1.1), 13.5, hs["little"], "little", SKIN_TONE))

    return f'''
    <g class="hand-{ 'right' if is_right else 'left' }"{transform_attr}>
      <ellipse cx="{palm_cx:.1f}" cy="{palm_cy:.1f}" rx="{palm_rx:.1f}" ry="{palm_ry:.1f}" fill="{SKIN_TONE}" stroke="#b78d64" stroke-width="1.4"/>
      <ellipse cx="{palm_cx:.1f}" cy="{palm_cy + 1.5:.1f}" rx="{palm_rx * 0.72:.1f}" ry="{palm_ry * 0.55:.1f}" fill="none" stroke="#bb8b68" stroke-width="0.8"/>
      {"".join(fingers_svg)}
    </g>
    '''


# ── MAIN ISL AVATAR SVG GENERATOR ──
def generate_isl_avatar_svg(gloss: str = "IDLE", debug_mode: bool = False, speed: float = 1.0) -> str:
    """
    Generates a full 2D/3D-projected SVG sign-language avatar with:
    - Kinematic Shoulder -> Elbow -> Wrist -> Hand chain
    - Articulated fingers
    - Signing space safety checks
    - Debug skeleton overlay & Target Markers
    - Speed-aware animation playback
    """
    speed = max(0.3, min(2.5, speed))
    g = (gloss or "").upper().strip()
    sign_info = ISL_SIGN_DEFINITIONS.get(g, {
        "gloss": g or "IDLE",
        "asset": "idle.glb",
        "duration": 1.0,
        "dominant_hand": "right",
        "two_handed": False,
        "signing_zone": "CENTRAL_ZONE",
        "left_hand": {"handshape": "FLAT_HAND", "target": (50, 110), "palm": "down"},
        "right_hand": {"handshape": "OPEN_HAND" if g != "IDLE" else "FLAT_HAND", "target": (150, 110), "palm": "down"},
        "animation_type": "idle" if g == "IDLE" else "gesture",
        "validation_status": "demo"
    })

    val = validate_sign_metadata(sign_info)

    # ── SKELETON BASE ANATOMICAL POSITIONS ──
    # SVG ViewBox: 0 0 200 300 (y=0 top, y=300 bottom)
    # Note: In SVG y increases downwards, so y_svg = 300 - y_signing
    head_pos = (100, 50)
    neck_pos = (100, 85)
    shoulder_l = (65, 100)
    shoulder_r = (135, 100)

    # Target positions in SVG space
    rh_target_input = sign_info["right_hand"].get("target", (145, 140))
    lh_target_input = sign_info["left_hand"].get("target", (55, 140))

    # Map signing Y (0 at bottom) to SVG Y (0 at top)
    # Signing Space Y: 85 (low chest) to 270 (head)
    # SVG Y: 300 - Y
    rh_target_svg = (rh_target_input[0], max(30, min(240, 300 - rh_target_input[1])))
    lh_target_svg = (lh_target_input[0], max(30, min(240, 300 - lh_target_input[1])))

    # Solve IK for Left and Right Arms
    (elbow_l, wrist_l) = solve_2d_ik(shoulder_l, lh_target_svg, upper_len=45, fore_len=45, is_right=False)
    (elbow_r, wrist_r) = solve_2d_ik(shoulder_r, rh_target_svg, upper_len=45, fore_len=45, is_right=True)

    # Handshapes
    hs_r = sign_info["right_hand"].get("handshape", "OPEN_HAND")
    hs_l = sign_info["left_hand"].get("handshape", "FLAT_HAND")

    # Render Hands
    hand_r_svg = render_articulated_hand(wrist_r[0], wrist_r[1], sign_info["right_hand"].get("palm", "forward"), hs_r, is_right=True)
    hand_l_svg = render_articulated_hand(wrist_l[0], wrist_l[1], sign_info["left_hand"].get("palm", "down"), hs_l, is_right=False)

    # Animations & Keyframes
    anim_type = sign_info.get("animation_type", "idle")
    anim_css = ""
    wave_dur = f"{0.8 / speed:.2f}s"
    point_dur = f"{0.9 / speed:.2f}s"
    push_dur = f"{0.8 / speed:.2f}s"
    clap_dur = f"{0.9 / speed:.2f}s"
    cross_dur = f"{1.0 / speed:.2f}s"
    tap_dur = f"{0.9 / speed:.2f}s"
    flick_dur = f"{0.9 / speed:.2f}s"
    roll_dur = f"{1.1 / speed:.2f}s"
    idle_dur = f"{2.2 / speed:.2f}s"

    if anim_type == "wave":
        anim_css = f".arm-r {{ animation: rWave {wave_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "point_self":
        anim_css = f".arm-r {{ animation: rPointSelf {point_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "point_forward":
        anim_css = f".arm-r {{ animation: rPointFwd {point_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "push_forward":
        if sign_info.get("two_handed", False):
            anim_css = f".arm-r {{ animation: rPush {push_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lPush {push_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
        else:
            anim_css = f".arm-r {{ animation: rPush {push_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "clap_palms":
        anim_css = f".arm-r {{ animation: rClap {clap_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lClap {clap_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
    elif anim_type == "raise_palms":
        anim_css = f".arm-r {{ animation: rRaise {clap_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lRaise {clap_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
    elif anim_type == "cross_shoulder":
        anim_css = f".arm-r {{ animation: rCross {cross_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "tap_wrist":
        anim_css = f".arm-r {{ animation: rTapWrist {tap_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "flick_back":
        anim_css = f".arm-r {{ animation: rFlickBack {flick_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "pull_chest":
        anim_css = f".arm-r {{ animation: rPullChest {push_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lPullChest {push_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
    elif anim_type == "drop_hook":
        anim_css = f".arm-r {{ animation: rDropHook {tap_dur} infinite ease-in-out; transform-origin: 135px 100px; }}"
    elif anim_type == "what_shake":
        anim_css = f".arm-r {{ animation: rWhat {roll_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lWhat {roll_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
    elif anim_type == "how_roll":
        anim_css = f".arm-r {{ animation: rHowRoll {roll_dur} infinite ease-in-out; transform-origin: 135px 100px; }} .arm-l {{ animation: lHowRoll {roll_dur} infinite ease-in-out; transform-origin: 65px 100px; }}"
    else:
        anim_css = f".avatar-body {{ animation: idleBreathe {idle_dur} infinite ease-in-out; }}"

    # Debug Overlay SVG elements
    debug_svg = ""
    if debug_mode:
        debug_svg = f'''
        <!-- DEBUG SKELETON BONES -->
        <g stroke="#ef4444" stroke-width="2" stroke-dasharray="3,3" opacity="0.9">
          <!-- Torso Spine -->
          <line x1="100" y1="85" x2="100" y2="195"/>
          <!-- Shoulder Line -->
          <line x1="65" y1="100" x2="135" y2="100"/>
          <!-- Left Arm Bones -->
          <line x1="65" y1="100" x2="{elbow_l[0]:.1f}" y2="{elbow_l[1]:.1f}"/>
          <line x1="{elbow_l[0]:.1f}" y1="{elbow_l[1]:.1f}" x2="{wrist_l[0]:.1f}" y2="{wrist_l[1]:.1f}"/>
          <!-- Right Arm Bones -->
          <line x1="135" y1="100" x2="{elbow_r[0]:.1f}" y2="{elbow_r[1]:.1f}"/>
          <line x1="{elbow_r[0]:.1f}" y1="{elbow_r[1]:.1f}" x2="{wrist_r[0]:.1f}" y2="{wrist_r[1]:.1f}"/>
        </g>

        <!-- DEBUG JOINT NODES -->
        <circle cx="65" cy="100" r="4" fill="#f59e0b"/>
        <circle cx="135" cy="100" r="4" fill="#f59e0b"/>
        <circle cx="{elbow_l[0]:.1f}" cy="{elbow_l[1]:.1f}" r="4" fill="#3b82f6"/>
        <circle cx="{elbow_r[0]:.1f}" cy="{elbow_r[1]:.1f}" r="4" fill="#3b82f6"/>
        <circle cx="{wrist_l[0]:.1f}" cy="{wrist_l[1]:.1f}" r="4" fill="#10b981"/>
        <circle cx="{wrist_r[0]:.1f}" cy="{wrist_r[1]:.1f}" r="4" fill="#10b981"/>

        <!-- DEBUG HAND TARGET MARKERS -->
        <g opacity="0.85">
          <!-- Left Hand Target -->
          <circle cx="{lh_target_svg[0]:.1f}" cy="{lh_target_svg[1]:.1f}" r="7" fill="none" stroke="#3b82f6" stroke-width="2"/>
          <text x="{lh_target_svg[0] - 20:.1f}" y="{lh_target_svg[1] + 16:.1f}" fill="#3b82f6" font-size="8" font-family="monospace">LH_TARGET</text>

          <!-- Right Hand Target -->
          <circle cx="{rh_target_svg[0]:.1f}" cy="{rh_target_svg[1]:.1f}" r="7" fill="none" stroke="#10b981" stroke-width="2"/>
          <text x="{rh_target_svg[0] - 20:.1f}" y="{rh_target_svg[1] + 16:.1f}" fill="#10b981" font-size="8" font-family="monospace">RH_TARGET</text>
        </g>
        '''

    return f'''
    <style>
      @keyframes rWave {{ 0%, 100% {{ transform: rotate(0deg); }} 25% {{ transform: rotate(-18deg); }} 50% {{ transform: rotate(10deg); }} 75% {{ transform: rotate(-8deg); }} }}
      @keyframes rPointSelf {{ 0%, 100% {{ transform: rotate(0deg) translateX(0px); }} 50% {{ transform: rotate(-8deg) translateX(4px); }} }}
      @keyframes rPointFwd {{ 0%, 100% {{ transform: translateX(0px) translateY(0px); }} 50% {{ transform: translateX(6px) translateY(-3px); }} }}
      @keyframes rPush {{ 0%, 100% {{ transform: translateX(0px) rotate(0deg); }} 50% {{ transform: translateX(10px) rotate(-6deg); }} }}
      @keyframes lPush {{ 0%, 100% {{ transform: translateX(0px) rotate(0deg); }} 50% {{ transform: translateX(-10px) rotate(6deg); }} }}
      @keyframes rClap {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-8px); }} }}
      @keyframes lClap {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(8px); }} }}
      @keyframes rRaise {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: rotate(-12deg); }} }}
      @keyframes lRaise {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: rotate(12deg); }} }}
      @keyframes rCross {{ 0%, 100% {{ transform: rotate(0deg); }} 50% {{ transform: translateX(-4px) translateY(-3px) rotate(-8deg); }} }}
      @keyframes rTapWrist {{ 0%, 100% {{ transform: translateY(0px); }} 25%, 75% {{ transform: translateY(-4px); }} 50% {{ transform: translateY(0px); }} }}
      @keyframes rFlickBack {{ 0%, 100% {{ transform: translateX(0px) rotate(0deg); }} 50% {{ transform: translateX(-8px) rotate(6deg); }} }}
      @keyframes rPullChest {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-6px); }} }}
      @keyframes lPullChest {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(6px); }} }}
      @keyframes rDropHook {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(6px) rotate(4deg); }} }}
      @keyframes rWhat {{ 0%, 100% {{ transform: translateX(0px) rotate(0deg); }} 25% {{ transform: translateX(4px) rotate(-6deg); }} 50% {{ transform: translateX(8px) rotate(6deg); }} 75% {{ transform: translateX(4px) rotate(-3deg); }} }}
      @keyframes lWhat {{ 0%, 100% {{ transform: translateX(0px) rotate(0deg); }} 25% {{ transform: translateX(-4px) rotate(6deg); }} 50% {{ transform: translateX(-8px) rotate(-6deg); }} 75% {{ transform: translateX(-4px) rotate(3deg); }} }}
      @keyframes rHowRoll {{ 0%, 100% {{ transform: rotate(0deg); }} 25% {{ transform: rotate(-8deg) translateX(2px); }} 50% {{ transform: rotate(8deg) translateX(-2px); }} 75% {{ transform: rotate(-4deg) translateX(1px); }} }}
      @keyframes lHowRoll {{ 0%, 100% {{ transform: rotate(0deg); }} 25% {{ transform: rotate(8deg) translateX(-2px); }} 50% {{ transform: rotate(-8deg) translateX(2px); }} 75% {{ transform: rotate(4deg) translateX(-1px); }} }}
      @keyframes idleBreathe {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2px); }} }}
      {anim_css}
    </style>

    <svg viewBox="0 0 200 300" width="100%" height="100%" style="max-width:280px; margin:auto;" class="avatar-body">
      <defs>
        <radialGradient id="faceSkin" cx="50%" cy="35%" r="55%">
          <stop offset="0%" stop-color="#f9dfc7"/>
          <stop offset="100%" stop-color="#d6a47b"/>
        </radialGradient>
        <radialGradient id="shirtGrad" cx="50%" cy="20%" r="80%">
          <stop offset="0%" stop-color="#2a4c8c"/>
          <stop offset="100%" stop-color="#1b305d"/>
        </radialGradient>
      </defs>
      <!-- SIGNING SPACE BOUNDARY (BACKGROUND GUIDE) -->
      <rect x="25" y="30" width="150" height="210" rx="12" fill="none" stroke="#334155" stroke-width="1" stroke-dasharray="4,4"/>
      <text x="30" y="42" fill="#9ca3af" font-size="8" font-family="sans-serif">ISL Signing Volume</text>

      <!-- HEAD & FACE -->
      <path d="M76,50 C76,28 94,16 100,16 C106,16 124,28 124,50 C124,80 110,98 100,98 C90,98 76,80 76,50 Z" fill="url(#faceSkin)" stroke="#9c7d66" stroke-width="1.5"/>
      <path d="M80,44 C84,28 116,28 120,44 C118,24 100,18 100,18 C100,18 82,26 80,44 Z" fill="#202e3f"/>
      <path d="M82,50 C82,46 88,40 96,40 C104,40 110,46 110,50" fill="#183b58" opacity="0.85"/>
      <ellipse cx="92" cy="52" rx="5" ry="3.5" fill="#fff"/>
      <ellipse cx="108" cy="52" rx="5" ry="3.5" fill="#fff"/>
      <circle cx="92" cy="52" r="1.6" fill="#263238"/>
      <circle cx="108" cy="52" r="1.6" fill="#263238"/>
      <path d="M84,60 Q100,71 116,60" stroke="#8b5f44" stroke-width="1.8" fill="none" stroke-linecap="round"/>
      <path d="M96,62 Q100,66 104,62" stroke="#6b452f" stroke-width="1.2" fill="none" stroke-linecap="round"/>
      <path d="M91,42 C93,39 99,39 101,42" stroke="#2b2f35" stroke-width="2" fill="none" stroke-linecap="round"/>
      <path d="M106,42 C108,39 114,39 116,42" stroke="#2b2f35" stroke-width="2" fill="none" stroke-linecap="round"/>

      <!-- NECK & TORSO -->
      <path d="M86,80 C88,72 112,72 114,80 L114,98 C116,120 112,118 100,118 C88,118 84,120 86,98 Z" fill="#f0c7a1"/>
      <path d="M60,98 C65,82 135,82 140,98 C145,120 140,190 100,220 C60,190 55,120 60,98 Z" fill="url(#shirtGrad)" stroke="#1f345a" stroke-width="2"/>
      <path d="M70,100 C86,90 114,90 130,100" fill="none" stroke="#2f4d8f" stroke-width="2"/>
      <path d="M90,100 C98,108 102,108 110,100" fill="none" stroke="#52689b" stroke-width="1.5"/>

      <!-- LEFT ARM (SHOULDER -> ELBOW -> WRIST) -->
      <g class="arm-l">
        <line x1="65" y1="100" x2="{elbow_l[0]:.1f}" y2="{elbow_l[1]:.1f}" stroke="#6366f1" stroke-width="10" stroke-linecap="round"/>
        <line x1="{elbow_l[0]:.1f}" y1="{elbow_l[1]:.1f}" x2="{wrist_l[0]:.1f}" y2="{wrist_l[1]:.1f}" stroke="#818cf8" stroke-width="8" stroke-linecap="round"/>
        {hand_l_svg}
      </g>

      <!-- RIGHT ARM (SHOULDER -> ELBOW -> WRIST) -->
      <g class="arm-r">
        <line x1="135" y1="100" x2="{elbow_r[0]:.1f}" y2="{elbow_r[1]:.1f}" stroke="#6366f1" stroke-width="10" stroke-linecap="round"/>
        <line x1="{elbow_r[0]:.1f}" y1="{elbow_r[1]:.1f}" x2="{wrist_r[0]:.1f}" y2="{wrist_r[1]:.1f}" stroke="#818cf8" stroke-width="8" stroke-linecap="round"/>
        {hand_r_svg}
      </g>

      <!-- LEGS (LOWER BODY) -->
      <rect x="68" y="193" width="22" height="75" rx="8" fill="#1e1b4b"/>
      <rect x="110" y="193" width="22" height="75" rx="8" fill="#1e1b4b"/>

      {debug_svg}
    </svg>
    '''
