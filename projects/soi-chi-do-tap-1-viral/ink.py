"""Ink-style characters (boy = Nét, girl = his partner) for scene composition. viewBox 0 0 200 240."""
INK, RED, PAPER = "#2A2622", "#C8402F", "#F4EFE6"
S = f'stroke="{INK}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"'
T = f'stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round" opacity=".55"'


def nest(inner, x, y=148, w=210):
    h = w * 1.2
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 200 240" overflow="visible">{inner}</svg>'


def boy(expr="neutral"):
    if expr == "back":
        return (f'<path d="M88 130 L88 168 M112 130 L112 168" {S}/>'
                f'<path d="M24 240 Q28 188 66 176 Q100 164 134 176 Q172 188 176 240" fill="{PAPER}" {S}/>'
                f'<path d="M86 170 Q100 176 114 170" {S}/><path d="M100 180 L100 240" {T}/>'
                f'<path d="M58 96 Q50 40 100 32 Q150 40 142 96 Q140 128 124 138 L76 138 Q60 128 58 96 Z" fill="{INK}"/>'
                f'<path d="M80 52 Q92 80 88 112 M104 46 Q112 80 108 120 M124 56 Q128 84 124 110" stroke="#6b625a" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
                f'<path d="M58 98 Q52 100 54 110 Q56 118 62 116 M142 98 Q148 100 146 110 Q144 118 138 116" {S}/>')
    base = (f'<path d="M88 146 L88 166 M112 146 L112 166" {S}/>'
            f'<path d="M24 240 Q28 188 66 176 L88 166 L112 166 L134 176 Q172 188 176 240 Z" fill="{PAPER}" stroke="none"/>'
            f'<path d="M24 240 Q28 188 66 176 L88 166 M112 166 L134 176 Q172 188 176 240" {S}/>'
            f'<path d="M88 166 L94 186 L100 172 L106 186 L112 166" {S}/><path d="M100 172 L100 240" {T}/>'
            f'<path d="M66 176 L78 240 M134 176 L122 240" {S}/>'
            f'<path d="M60 92 Q58 130 76 146 Q100 162 124 146 Q142 130 140 92" fill="{PAPER}" {S}/>'
            f'<path d="M60 100 Q52 98 54 110 Q56 120 63 118 M140 100 Q148 98 146 110 Q144 120 137 118" {S}/>'
            f'<path d="M100 102 L96 124 L103 125" stroke="{INK}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M58 100 Q48 52 86 36 Q128 22 148 58 Q152 80 142 98 Q140 78 130 68 Q118 82 96 76 Q80 72 70 84 Q62 90 58 100 Z" fill="{INK}"/>'
            f'<path d="M92 44 Q112 46 126 60 M78 52 Q90 54 98 64" stroke="#6b625a" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    E = {
        "neutral": (f'<path d="M72 96 L90 94 M110 94 L128 96" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                    f'<g class="blink"><path d="M75 107 Q82 102 90 106 M110 106 Q118 102 125 107" {S}/>'
                    f'<circle cx="83" cy="107" r="2.6" fill="{INK}"/><circle cx="117" cy="107" r="2.6" fill="{INK}"/></g>'
                    f'<path d="M91 136 Q100 138 109 136" {S}/>'),
        "shock": (f'<path d="M72 90 Q81 85 90 89 M110 89 Q119 85 128 90" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                  f'<g class="blink"><circle cx="83" cy="106" r="5" fill="{PAPER}" {S}/><circle cx="117" cy="106" r="5" fill="{PAPER}" {S}/>'
                  f'<circle cx="83" cy="106" r="2" fill="{INK}"/><circle cx="117" cy="106" r="2" fill="{INK}"/></g>'
                  f'<ellipse cx="100" cy="138" rx="5" ry="6" {S}/>'),
        "plead": (f'<path d="M72 99 L90 93 M128 99 L110 93" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                  f'<g class="blink"><path d="M75 107 Q82 104 90 107 M110 107 Q118 104 125 107" {S}/>'
                  f'<circle cx="83" cy="110" r="2.6" fill="{INK}"/><circle cx="117" cy="110" r="2.6" fill="{INK}"/></g>'
                  f'<path d="M90 138 Q95 134 100 138 Q105 142 110 138" {S}/>'),
        "calm": (f'<path d="M72 98 L90 96 M110 96 L128 98" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                 f'<path d="M75 108 Q82 112 90 108 M110 108 Q118 112 125 108" {S}/>'
                 f'<path d="M92 137 L108 137" {S}/>'),
        "smile": (f'<path d="M72 95 L90 93 M110 93 L128 95" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
                  f'<path d="M75 109 Q82 103 90 109 M110 109 Q118 103 125 109" {S}/>'
                  f'<path d="M90 134 Q100 142 110 134" {S}/>'),
    }
    return base + E[expr]


def girl(expr="neutral"):
    if expr == "back":
        return (f'<path d="M92 130 L92 168 M108 130 L108 168" {S}/>'
                f'<path d="M36 240 Q40 194 72 182 Q100 172 128 182 Q160 194 164 240" fill="{PAPER}" {S}/>'
                f'<path d="M52 100 Q44 38 100 32 Q156 38 148 100 L154 236 Q100 246 46 236 Z" fill="{INK}"/>'
                f'<path d="M76 60 Q70 150 74 228 M100 44 Q96 150 100 236 M124 60 Q130 150 126 228" stroke="#6b625a" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    base = (f'<path d="M52 100 Q44 40 100 34 Q156 40 148 100 L156 228 Q100 238 44 228 Z" fill="{INK}"/>'
            f'<path d="M92 146 L92 168 M108 146 L108 168" {S}/>'
            f'<path d="M36 240 Q40 194 72 182 L92 168 L108 168 L128 182 Q160 194 164 240 Z" fill="{PAPER}" stroke="none"/>'
            f'<path d="M36 240 Q40 194 72 182 L92 168 M108 168 L128 182 Q160 194 164 240" {S}/>'
            f'<path d="M86 172 Q100 188 114 172" {S}/><path d="M60 200 Q62 220 60 240 M140 200 Q138 220 140 240" {T}/>'
            f'<path d="M64 94 Q62 132 80 146 Q100 158 120 146 Q138 132 136 94" fill="{PAPER}" {S}/>'
            f'<path d="M100 106 L98 122 L102 123" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M62 102 Q58 50 100 46 Q142 50 138 102 Q130 80 114 72 Q100 86 80 80 Q70 88 62 102 Z" fill="{INK}"/>'
            f'<path d="M58 120 Q56 170 64 200 M142 120 Q144 170 136 200" stroke="{INK}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<circle cx="76" cy="126" r="6" fill="#E9A99B" opacity=".45"/><circle cx="124" cy="126" r="6" fill="#E9A99B" opacity=".45"/>')
    E = {
        "neutral": (f'<path d="M76 98 L89 97 M111 97 L124 98" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
                    f'<g class="blink"><path d="M76 108 Q83 102 90 107 M110 107 Q117 102 124 108" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                    f'<circle cx="83" cy="109" r="2.8" fill="{INK}"/><circle cx="117" cy="109" r="2.8" fill="{INK}"/></g>'
                    f'<path d="M94 134 Q100 136 106 134" {S}/>'),
        "pout": (f'<path d="M76 100 L89 96 M124 100 L111 96" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
                 f'<g class="blink"><path d="M76 108 Q83 104 90 108 M110 108 Q117 104 124 108" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                 f'<circle cx="86" cy="110" r="2.8" fill="{INK}"/><circle cx="120" cy="110" r="2.8" fill="{INK}"/></g>'
                 f'<path d="M94 136 Q100 132 106 136" {S}/>'),
        "hope": (f'<path d="M76 96 Q83 92 89 95 M111 95 Q117 92 124 96" stroke="{INK}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                 f'<g class="blink"><path d="M76 107 Q83 101 90 106 M110 106 Q117 101 124 107" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                 f'<circle cx="85" cy="106" r="3" fill="{INK}"/><circle cx="119" cy="106" r="3" fill="{INK}"/></g>'
                 f'<path d="M95 135 Q100 137 105 135" {S}/>'),
        "cry": (f'<path d="M76 100 L89 95 M124 100 L111 95" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<path d="M76 108 Q83 112 90 108 M110 108 Q117 112 124 108" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                f'<path d="M80 113 Q78 124 80 134 M120 113 Q122 124 120 134" stroke="#7FA8CC" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                f'<g class="tear"><path d="M80 134 Q77 140 80 143 Q83 140 80 134 Z" fill="#7FA8CC"/></g>'
                f'<g class="tear2"><path d="M120 134 Q117 140 120 143 Q123 140 120 134 Z" fill="#7FA8CC"/></g>'
                f'<path d="M92 140 Q100 132 108 140 Q100 137 92 140 Z" {S}/>'),
        "smile": (f'<path d="M76 97 L89 96 M111 96 L124 97" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
                  f'<path d="M76 109 Q83 103 90 109 M110 109 Q117 103 124 109" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                  f'<path d="M92 133 Q100 141 108 133" {S}/>'),
    }
    return base + E[expr]
