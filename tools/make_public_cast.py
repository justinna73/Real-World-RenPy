"""Draw the public game's original layered vector cast. Only Python is needed.

Run python tools/make_public_cast.py from the project root or pass a destination.
All layers share an 840 by 1300 artboard. Hair, outfit, face and glasses change
independently so that the same student can appear in any scene.
"""
from pathlib import Path
import sys


def path(d, fill="none", line="none", width=3, extra=""):
    return (f'<path d="{d}" fill="{fill}" stroke="{line}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def oval(x, y, rx, ry, fill, line="none", width=2, extra=""):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" '
            f'stroke="{line}" stroke-width="{width}" {extra}/>')


def gradient(name, *colors):
    stops = "".join(f'<stop offset="{100*i/(len(colors)-1):g}%" stop-color="{v}"/>'
                    for i, v in enumerate(colors))
    return f'<linearGradient id="{name}" x1="0%" x2="0%" y1="0%" y2="100%">{stops}</linearGradient>'


def pair(art):
    return art + '<g transform="translate(840,0) scale(-1,1)">' + art + '</g>'


INK = "#39344a"
SKIN = "#8b5356"
HAIR = "url(#hair)"
SHADOW = "#747083"
LIGHT = "#fffbf7"


def hair(back, style):
    # Neutral tones take a saved color tint in the game.
    out = '<defs>' + gradient("hair", "#e1dbe6", "#fff7f4", "#cdc6d6", "#aba0b9", "#f3e2e7") + '</defs>'
    if back:
        if style == 0:
            # Long waves
            out += path("M265 166 Q178 256 198 503 C223 718 143 864 72 879 Q136 891 174 849 Q148 909 115 932 Q173 926 224 890 Q211 940 136 1000 Q235 993 330 909 L518 917 Q590 988 719 947 Q668 921 642 883 Q690 916 766 901 C611 788 681 607 647 352 C636 80 400 31 265 166Z", HAIR, INK)
            out += pair(path("M261 321 C239 555 307 766 172 881 Q212 855 247 820 C217 927 173 927 160 968 Q364 822 318 471Z", SHADOW))
            out += pair(path("M203 371 C196 581 270 713 81 854 M242 527 Q296 808 127 926", line="#5d536d", width=2))
            out += path("M263 318 Q421 453 592 310 L607 692 L274 689Z", SHADOW)
        elif style == 1:
            # Blunt bob
            out += path("M229 202 C154 303 223 556 151 612 Q194 632 213 608 Q209 629 190 649 Q289 665 329 623 Q319 650 309 656 Q415 643 461 602 Q627 686 701 613 Q657 586 651 525 C671 228 578 112 407 117Z", HAIR, INK)
            out += pair(path("M234 453 Q245 597 209 616 Q277 604 310 535 Q295 613 274 646 L420 596 V400Z", SHADOW))
            out += pair(path("M201 389 Q213 540 177 589 M222 456 Q234 576 203 588", line=LIGHT, width=5))
        elif style == 2:
            # Shoulder-length twin tails
            out += pair(path("M245 256 C112 149 60 324 111 453 Q161 586 99 604 Q188 626 174 491 Q237 661 73 706 Q251 727 241 491 Q209 358 302 320Z", HAIR, INK) +
                        path("M153 264 Q93 293 112 369 L135 341 L148 360 Q162 286 210 265Z", LIGHT) +
                        path("M179 399 Q268 676 117 712 Q241 686 248 480 Z", SHADOW) +
                        path("M243 248 Q201 187 147 196 L182 256 L156 305 Q206 315 258 271Z", "#766d88", INK))
            out += oval(420, 337, 211, 229, SHADOW, INK, 4)
        else:
            # High ponytail
            out += path("M474 118 Q570 40 624 119 Q714 91 752 245 Q695 172 652 183 Q742 208 706 484 C682 645 790 662 779 628 Q795 675 734 681 Q691 681 673 655 Q696 717 753 723 C598 757 540 632 567 439 L494 201Z", HAIR, INK, 4)
            out += path("M561 124 C698 149 680 384 652 527 Q656 397 624 367 Q622 592 654 669 Q546 468 561 124", SHADOW)
            out += path("M633 151 Q735 193 706 331 L684 289 L676 311 Q677 233 633 151", LIGHT)
            out += oval(420, 319, 204, 221, SHADOW, INK, 4)
        return out

    out += path("M230 347 C163 153 295 43 398 58 Q425 36 463 63 C616 96 676 269 609 371 Q583 219 480 195 L348 173 Q261 229 230 347Z", HAIR, INK, 4)
    out += pair(path("M332 105 Q194 137 211 355 Q199 518 263 633 Q241 551 256 453 Q266 556 295 570 Q249 291 339 200", HAIR, INK, 3) +
                path("M212 388 Q224 532 252 585 Q214 409 244 291", SHADOW) +
                path("M295 176 Q203 236 239 483 Q215 280 295 176", LIGHT))
    bangs = (
        "M243 310 Q194 121 373 83 Q580 45 607 321 Q570 303 536 277 L529 290 L511 286 L498 253 L501 282 L423 271 L415 229 L409 269 L361 269 L349 251 L350 273 L302 287 L290 259 L287 292Z",
        "M237 299 Q237 124 364 85 Q528 52 604 266 Q541 247 507 194 Q514 238 558 284 Q445 274 409 171 Q415 250 330 297 Q355 261 357 232 Q308 297 237 299Z",
        "M238 315 C175 87 565 -70 606 312 Q508 286 472 181 Q456 296 395 286 Q406 271 414 218 Q363 294 304 290 L324 256 Q288 299 238 315Z",
        "M240 301 C172 111 521 -72 608 307 Q520 285 495 179 Q489 287 357 316 Q403 292 418 250 Q345 307 272 286 Q305 275 336 237 Q293 278 240 301Z",
    )
    out += path(bangs[style], HAIR, INK, 3)
    highlights = (
        "M252 204 Q304 147 384 156 L377 169 Q427 146 491 164 L486 175 Q527 164 575 224 Q514 193 487 198 L492 186 L464 196 L459 184 Q432 181 401 197 L404 181 Q357 176 309 201 L319 181Z",
        "M263 208 Q318 132 361 147 Q357 166 342 177 L348 163 Q310 194 263 208 M410 141 Q535 125 574 222 Q529 198 485 173 L489 190 Q443 171 410 141",
        "M250 224 Q287 143 361 157 L342 175 L355 167 Q336 203 264 214 L284 194Z M447 147 Q540 136 588 240 L542 200 L538 215 Q491 189 447 147",
        "M258 204 Q348 114 455 111 Q437 133 401 161 L414 142 Q358 165 341 182 L354 156Z M505 135 Q570 148 587 222 Q544 196 505 135",
    )
    out += path(highlights[style], LIGHT)
    strokes = (
        "M284 192 Q288 221 287 273 M347 132 Q334 206 345 250 M416 142 Q412 211 416 242 M484 153 Q479 211 502 260 M528 162 Q529 221 541 258",
        "M390 110 Q402 239 341 278 M359 134 Q340 238 279 272 M442 107 Q467 251 530 262",
        "M434 100 Q439 223 369 248 M403 110 Q370 224 323 268 M490 113 Q502 212 558 253",
        "M486 107 Q456 247 320 276 M448 107 Q391 209 328 244 M511 154 Q540 247 579 278",
    )
    out += path(strokes[style], line="#a59bb2", width=2)
    out += path("M375 73 Q457 34 490 82 M227 161 Q260 86 334 81", line="#74627d", width=2)
    return out


def body(outfit):
    out = ('<defs>' + gradient("skin", "#f1aa94", "#ffe3c6", "#fff2dd") +
           gradient("fabric", "#fffdf9", "#f1f0f5", "#c6c5d9") + '</defs>')
    # Neck and shoulders, both arms. The pose relaxes outward at the elbows.
    out += path("M354 458 L350 560 Q347 578 299 591 L217 620 Q177 643 164 787 L133 998 Q132 1054 159 1307 H261 L232 1021 L275 789 L564 789 L608 1021 L580 1307 H683 Q709 1054 706 998 L676 787 Q663 643 623 620 L541 591 Q493 580 490 560 L486 458Z", "url(#skin)", SKIN, 4)
    out += path("M351 552 L353 493 H485 L489 551 Q455 601 345 574Z", "#e7907b")
    out += pair(path("M221 668 C281 693 189 1000 231 1193 L257 1307 H213 Q194 1075 183 1031 L206 958Z", "#f5b198"))
    if outfit == "swim":
        out += path("M304 590 L352 574 Q359 663 420 663 Q481 663 488 574 L536 590 Q529 714 578 754 L548 989 Q597 1140 588 1303 H252 Q243 1140 292 989 L262 754 Q311 714 304 590Z", "#21314e", INK, 4)
        out += pair(path("M329 581 Q317 717 278 751 L304 966 L258 1282 L299 1212 L340 942 L302 765 Q351 677 346 601Z", "#56c6c6") +
                    path("M337 588 Q364 713 420 698", line="#f6ffff", width=7))
        out += path("M295 1173 Q421 1190 545 1173 L563 1300 H277Z", "#2e456b")
    elif outfit == "hoodie":
        out += path("M319 549 L519 549 Q680 525 623 651 Q738 705 738 1029 L711 1258 L584 1250 L568 1150 L573 1301 H267 L272 1150 L256 1250 L129 1258 L102 1029 Q102 705 217 651 Q160 525 319 549Z", "url(#fabric)", INK, 4)
        out += pair(path("M221 658 Q315 751 416 696 Q210 669 238 564 Q180 571 221 658", "#b2b3cc") +
                    path("M275 771 L285 901 L253 983 L295 952 L257 1040 L286 1024 L256 1161 L236 1098 L195 1122 L242 1048Z", "#bcbfd3") +
                    path("M224 712 Q263 754 254 879 L249 1127", line=INK, width=3))
        out += path("M303 556 Q415 612 537 556 Q523 646 420 676 Q327 646 303 556Z", "#fffef9", INK, 3)
        out += pair(path("M359 669 Q340 752 351 884", line="#636081", width=8) +
                    oval(359, 669, 10, 11, "#f6c277", INK))
        out += path("M339 994 H501 Q502 1051 554 1072 V1165 H286 V1072 Q338 1051 339 994Z", "#dddeec", "#9494b4", 4)
        out += path("M446 793 Q427 765 444 755 Q460 742 470 759 Q480 742 495 755 Q512 771 470 810Z", "#ef8599", INK)
        out += path("M252 1233 H588 V1307 H252Z", "#434663", INK)
    else:
        out += path("M320 569 Q420 636 520 569 L640 617 Q691 641 704 817 L580 853 L559 780 L580 918 L551 989 L593 1300 H247 L289 989 L260 918 L281 780 L260 853 L136 817 Q149 641 200 617Z", "url(#fabric)", INK, 4)
        out += pair(path("M198 748 L243 791 L262 708 L271 777 L255 848 L143 820 L165 809 L218 817Z", "#c0c1d9") +
                    path("M266 698 L280 764 M271 943 L326 972 L301 915 M330 707 L361 909", line="#b4b2cb", width=4))
        if outfit == "uniform":
            out += path("M287 1003 Q420 1026 553 1003 L615 1303 H225Z", "#454762", INK, 4)
            out += pair(path("M321 1012 L266 1300 L307 1300 L340 1016 M381 1023 L351 1300 H393 L398 1015", "#2c3049") +
                        path("M248 1146 L420 1166 M237 1206 L420 1226 M310 1018 L269 1306 M372 1017 L351 1306", line="#86809b", width=5))
            out += path("M281 987 Q419 1018 559 987 L563 1023 Q420 1057 277 1023Z", "#272c48", INK)
            out += pair(path("M146 775 L264 807 L260 853 L136 817Z", "#383c68", INK) +
                        path("M142 797 L261 830", line=LIGHT, width=5))
            out += path("M223 611 L318 570 Q322 634 420 741 Q518 634 522 570 L617 611 Q579 702 420 785 Q261 702 223 611Z", "#343866", INK, 4)
            out += pair(path("M247 605 Q268 666 411 759", line=LIGHT, width=7))
            out += pair(path("M410 751 Q295 668 294 729 Q279 789 306 802 L402 771 L350 913 L398 889 L420 796 L433 753Z", "#d84a61", "#8d2f52", 4) +
                        path("M316 744 Q332 732 394 759 Q350 748 309 786 M399 799 L363 880 L381 868Z", "#9b3252"))
            out += path("M398 738 Q420 728 442 738 L437 789 Q420 801 403 789Z", "#fd7080", "#8d2f52", 4)
            out += oval(420, 764, 11, 12, "#fcc870", "#824c43", 2)
        else:
            out += pair(path("M299 583 L344 563 L421 635 L362 700 Q306 671 299 583Z", LIGHT, "#a4909d", 3))
            out += path("M275 615 L315 600 L330 786 Q420 808 510 786 L525 600 L565 615 L556 775 L584 886 L560 998 L646 1308 H194 L280 998 L256 886 L284 775Z", "#95aebd", INK, 4)
            out += pair(path("M280 1000 L240 1303 L300 1303 L314 1000 M361 998 L331 1303 L383 1303Z", "#718a9b") +
                        oval(303, 761, 11, 11, "#f6ba76", INK) +
                        path("M315 795 Q351 942 315 990 M383 798 L355 978", line="#4f697e", width=2))
            out += path("M265 978 Q420 995 575 978 L578 1010 Q420 1028 262 1010Z", "#553f50", INK, 3)
            out += path("M392 985 H448 V1015 H392Z", line="#ffd489", width=7)
    # Face, ears and soft fringe shadows
    out += pair(oval(245, 392, 35, 53, "#ffe0c7", SKIN, 3) +
                path("M226 396 Q237 361 253 404 L235 419", line="#e39786", width=4))
    out += path("M244 331 Q253 129 420 130 Q587 129 596 331 L593 411 C581 466 462 542 420 542 C378 542 259 466 247 411Z", "url(#skin)", SKIN, 4)
    out += path("M251 354 Q306 285 370 282 L395 251 L402 272 Q511 277 593 345 L567 212 L414 144 L256 211Z", "#f1a796", extra='opacity=".39"')
    return out



def expression(face):
    # 0 calm, 1 smile, 2 happy, 3 surprised, 4 sad, 5 tease, 6 angry,
    # 7 shy, 8 laugh, 9 pout, 10 flustered, 11 sleepy, 12 beam,
    # 13 tearful, 14 grumble, 15 shock, 16 frightened.
    glow = "#ff7e91"
    out = ('<defs>' + gradient("iris", "#281a35", "#7b1e3c", "#db305c", "#ff9977") +
           '<radialGradient id="blush"><stop offset="0%" stop-color="' + glow +
           '" stop-opacity=".9"/><stop offset="100%" stop-color="' + glow +
           '" stop-opacity="0"/></radialGradient></defs>')
    if face in (1, 2, 5, 7, 8, 10, 12, 13):
        out += pair(oval(310, 425, 37, 27, "url(#blush)", extra='opacity="' +
                         (".87" if face in (7, 10) else ".5") + '"'))
    if face == 16:
        out += path("M255 339 Q422 295 585 339 L581 392 Q419 372 259 395Z", "#676296", extra='opacity=".25"')
    eye = ""
    half = face in (7, 9, 11, 14)
    startled = face in (3, 10, 15, 16)
    closed = face in (2, 8)
    if closed:
        eye = path("M281 355 Q323 381 385 387 Q316 397 300 370Z" if face == 2 else
                   "M281 365 Q339 314 384 385 Q340 340 289 378 L280 363 L300 367",
                   "#22192c", "#22192c", 5)
    else:
        shape = ("M292 358 Q331 350 384 366 Q367 409 319 400 Q295 395 292 358Z" if half else
                 "M288 345 Q319 287 377 336 Q399 377 367 399 Q298 424 288 345Z" if startled else
                 "M290 340 Q335 297 381 352 Q388 391 356 401 Q296 405 290 340Z")
        eye += path(shape, "#fffdfb", "#925461", 2)
        # Some Ren'Py renderers ignore SVG clipping paths. Each iris and
        # upper shadow follows its visible lid contour directly.
        if half:
            eye += path("M297 358 Q330 351 381 366 Q334 363 298 374Z", "#cec6d8")
            x = 324 if face == 7 else 339
            eye += path(f"M{x-24} 357 q26 -3 50 2 c0 53 -48 53 -50 -2Z",
                        "url(#iris)", "#28182f", 3)
            eye += path(f"M{x-11} 357 h22 q0 21 -11 21 q-11 0 -11 -21Z", "#30152a")
            eye += oval(x-10, 366, 7, 6, "#ffffff")
            eye += oval(x+13, 373, 4, 4, "#fff2ff")
            eye += path(f"M{x-11} 385 q13 8 24 -3 q-8 19 -24 3", "#ffcb9c")
        else:
            eye += path("M292 344 Q333 286 375 337 Q378 342 379 352 Q331 321 293 359Z"
                        if startled else "M294 345 Q334 295 379 351 Q341 332 294 363Z", "#cec6d8")
            if startled:
                eye += oval(339, 362, 21, 31, "url(#iris)", "#28182f", 4)
            else:
                eye += path("M308 334 Q336 307 368 337 C379 424 299 422 308 334Z",
                            "url(#iris)", "#28182f", 4)
            eye += oval(339, 357, 12, 24, "#30152a")
            eye += oval(328, 342, 11, 11, "#ffffff")
            eye += oval(354, 367, 5, 5, "#fff2ff")
            eye += path("M323 382 q18 15 33 -3 q-11 28 -33 3", "#ffcb9c")
        lash = ("M274 351 Q308 340 384 364 Q324 353 299 364 Q297 376 300 379 Q286 375 274 351" if half else
                "M276 330 Q335 279 381 344 Q334 298 293 344 L292 365 Q284 344 276 330" if startled else
                "M271 325 Q283 332 301 325 Q351 295 384 355 Q347 303 295 345 L297 369 Q280 349 271 325")
        eye += path(lash, "#23172c", "#23172c", 3)
        if face in (4, 13, 16):
            eye += oval(303, 394, 9, 5, "#d8f3ff", "#a5b6ce", 1)
        if face == 13:
            eye += path("M299 395 Q281 429 299 430 Q309 429 299 395Z", "#d8f3ff", "#a5b6ce", 2)
    brow = ("M281 292 Q321 294 385 325" if face in (6, 9, 14) else
            "M295 300 Q346 303 379 277" if face in (4, 7, 10, 13, 16) else
            "M287 293 Q330 260 382 287" if startled else "M293 307 Q333 283 373 305")
    eye += path(brow, line="#583847", width=5)
    if face == 5:
        out += eye
        out += '<g transform="translate(840,0) scale(-1,1)">' + path(
            "M282 364 Q321 332 380 371 Q328 346 296 383Z", "#281a35", INK, 3) + path(brow, line="#583847", width=5) + '</g>'
    else:
        out += pair(eye)
    out += path("M419 401 L414 412 L423 413Z", "#d89179")
    mouths = (
        "M402 465 Q422 460 438 465",
        "M389 454 Q420 477 451 454",
        "M376 450 Q420 476 464 450 Q418 534 376 450Z",
        "M404 466 Q420 434 436 466 Q430 494 410 487Z",
        "M397 465 Q419 454 443 465",
        "M394 457 Q425 481 458 443",
        "M385 467 Q419 439 455 467 L447 485 Q422 466 393 485Z",
        "M402 460 Q422 476 438 460",
        "M368 444 Q421 453 472 444 Q421 531 368 444Z",
        "M402 461 Q406 449 422 459 Q433 450 438 462",
        "M397 468 L408 449 L428 455 L444 470 Q422 493 397 468Z",
        "M407 469 Q420 458 433 469",
        "M379 447 Q420 456 461 447 Q417 510 379 447Z",
        "M393 473 Q421 444 447 473",
        "M389 472 L405 461 L443 461",
        "M387 471 Q421 417 453 471 L440 492 L397 492Z",
        "M391 470 L404 460 L418 466 L431 459 L448 474",
    )
    mouth = mouths[face]
    out += path(mouth, "#dc7081" if mouth.endswith("Z") else "none", "#77414f", 4)
    if face in (2, 8, 12):
        out += path("M403 475 Q417 462 438 474 Q416 491 403 475", "#ffafb1")
    return out


def glasses():
    return pair(path("M261 325 Q289 306 388 329 Q407 360 380 391 Q311 422 278 392 Q266 379 261 325Z",
                     "none", "#462e48", 9) +
                path("M280 341 L303 333 M280 357 L293 348", line="#fff", width=4)) + path(
                    "M392 345 Q420 329 448 345", line="#462e48", width=9)


def build(destination):
    root = Path(destination)
    root.mkdir(parents=True, exist_ok=True)
    layers = {"glasses": glasses()}
    layers.update({name: body(name) for name in ("uniform", "dress", "hoodie", "swim")})
    layers.update({f"face{i}": expression(i) for i in range(17)})
    for side in ("back", "front"):
        layers.update({f"{side}{i}": hair(side == "back", i) for i in range(4)})
    for name, layer in layers.items():
        source = ('<svg xmlns="http://www.w3.org/2000/svg" width="840" height="1300" '
                  'viewBox="0 0 840 1300">' + layer + '</svg>\n')
        (root / (name + ".svg")).write_text(source, encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "game/gui/cast")
