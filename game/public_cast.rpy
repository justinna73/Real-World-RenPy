# The public edition uses an original SVG cast from tools/make_public_cast.py.
# Its neutral hair layers take the same palette index as the player's saves.
init python:
    def rw_public_portrait(p, face=0, street=False, stage=False, swim=False):
        scale = (.85 if p["kit"] == 0 else .82) if stage else rw_factor
        size = (round(840 * scale), round(1300 * scale))
        def art(key, matrix=None):
            return Transform("gui/cast/" + key + ".svg", xysize=size, matrixcolor=matrix)

        jiwoo = p.get("jiwoo", False)
        palette = (("#fdda8d", "#ddddeb", "#f59ab7", "#ac7669", "#45415c"),
                   ("#fdda8d", "#ac7669", "#ddddeb", "#f59ab7", "#45415c"))
        color = palette[p["kit"]][p["color"]]
        hair = HueMatrix(p.get("hair_hue", 0)) * TintMatrix(color)
        back = 0 if jiwoo else p["back"]
        front = 0 if jiwoo else p["front"]
        costume = "uniform"
        if swim:
            costume = "swim"
        elif street:
            costume = "dress" if rw.casual_outfit(p) == 2 else "hoodie"
        parts = [(0,0), art("back" + str(back), hair),
                 (0,0), art(costume), (0,0), art("front" + str(front), hair)]
        eyes = art("face" + str(face))
        if jiwoo:
            parts.extend([(0,0), eyes])
        else:
            # Keep the mouth and blush warm when changing the eye color.
            tone = (75, -110, 25, -60, 145)[p["color"]]
            cut = round(400 * scale)
            width, height = size
            parts.extend([(0,0), Transform(eyes, crop=(0,0,width,cut), matrixcolor=HueMatrix(tone)),
                          (0,cut), Transform(eyes, crop=(0,cut,width,height-cut))])
        if p.get("glasses"):
            parts.extend([(0,0), art("glasses")])
        return Composite(size, *parts)
