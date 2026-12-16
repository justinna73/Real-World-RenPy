"""English presentation of the same ordered shop, hobbies, and student records."""
import rw_hobbies
import rw_persona
import rw_locale

GIFTS = [
    ("Strawberry Milk", "A little carton of milk blended with fresh strawberries. Best served cold after school."),
    ("Game Keychain", "A miniature gamepad for your bag. The tiny buttons really click."),
    ("Film Camera", "A disposable camera with 27 shots. Who gets the first one?"),
    ("Salt Rolls", "A box of 20 buttery rolls, just right for sharing at a club meeting."),
    ("Lemon Soda", "A cooler packed with 40 bottles of homemade soda for sports day."),
    ("Mechanical Pencil", "A light pencil with a comfortable grip and an eraser tucked under its cap."),
    ("Starlight Notebook", "Tilt the cover to see the stars shimmer. The pages are warm ivory."),
    ("Wristband", "A soft cotton band to wipe away sweat without breaking stride."),
    ("Team Jersey", "Two white stripes on the shoulders and your favorite number on the back."),
    ("Short Stories", "Three signed volumes of stories set in the backstreets of Seoul."),
    ("Flower Tea Set", "Twelve seasonal teas, a handmade teapot and two petal-shaped cups."),
    ("Baseball Cap", "A curved brim to keep the sun out, finished with a tiny embroidered motif."),
    ("3D Puzzle", "Piece together a view of Seoul by night that fits in your palm."),
    ("Basketball", "A textured ball with a steady bounce for afternoons on the court."),
    ("Wireless Gamepad", "A cordless controller for a second player on the sofa."),
    ("Running Watch", "Keep track of your time and distance on the river trail."),
    ("Fountain Pen", "A smooth nib and a bottle of deep blue ink for handwritten notes."),
    ("Headphones", "Soft over-ear cushions and enough detail to hear every instrument."),
    ("Telescope", "See craters on the moon. Includes a folding tripod."),
    ("Bicycle", "A lightweight frame and a little bell, perfect for a ride along the Han."),
    ("StXrbucks Voucher", "A digital coupon for a hot drink at a nearby café."),
    ("NintXndo Switch 2", "A handheld console with detachable controllers. Hand one to a friend."),
    ("XbXx Console", "A TV console, a wireless controller and a two-player co-op game."),
    ("Designer Bag", "A collaboration between C and H, known for its hand-stitched leather and gold clasp."),
    ("Gaming PC", "A gaming and streaming setup with quiet cooling and a large monitor."),
    ("Dessert Catering", "Fruit tarts and macarons for 300 people. Enough for a school festival."),
    ("Journal Stickers", "Clear stickers filled with sparkling stars for the corners of your journal."),
    ("Electric Guitar", "A sky-blue guitar with a bright tone and a small practice amp."),
    ("Study Tablet", "Follow a lecture next to your workbook on one screen. Stylus included."),
    ("Laptop", "Light, quiet enough for the library and ready for a full day on one charge."),
]

_ACTIVITIES = """Makeup|K-pop fandom|Binge-watching dramas|Music|Live shows|Café hopping|Variety shows|Gaming|OX Watch|Walking
Collecting photo cards|Webtoons|Karaoke|Dance challenges|Short videos|Photography|Dessert cafés|Badminton|Watching baseball|Running
Putting outfits together|Movies|Photo booths|Concert fan cams|Basketball|Baking|Journaling|Rhythm games|Fan art|Nail art
Soccer|Piano|Cycling|Board games|Swimming|Romance novels|Anime|Video editing|Making desserts|Pet videos
Volleyball|Guitar|Finding great tteokbokki|Cover songs|Making fan merch|Puzzle games|Cooking|Stationery shops|Musicals|Co-op games
Film photography|Watercolors|Mystery novels|Table tennis|Tennis|Keeping a diary|Knitting|Collecting perfume|Watching esports|Hiking
Book club|Bass guitar|Drums|Growing flowers|Art museums|Yoga|Climbing|Visiting arcades|Bakery tours|Designing stickers
Writing short stories|Dance club|Textile crafts|Vinyl records|Escape rooms|Birdwatching|Stargazing|Pottery|Embroidery|Field recording
Copying passages by hand|Making miniatures|Magic tricks|Stamp collecting|Reading plays|Go|Chess|Origami|Skateboarding|Electronic music
Pressing plants|Glasswork|Model kits|Hand lettering|Indie game design|Kayaking|Music boxes|Drawing maps|Soap making|Stop-motion animation"""
HOBBIES = dict(zip((h for group in rw_hobbies.GROUPS for h in group),
                   _ACTIVITIES.replace("\n","|").split("|")))
TRAITS = ("Hides her shyness with jokes and shows she cares in little ways.",
          "Quiet and direct. Notices even the smallest changes.",
          "Wears her heart on her sleeve and cheers on every little win.",
          "Gets attached and remembers even offhand remarks.",
          "Picks up on shifts in tone and takes her time opening up.")
DETAILS = ("Hey, I can do that too, you know.", "Sure. Let's see how it goes.",
           "Wait, really? That's amazing!", "I remember you saying that.", "Can I ask you something?")
PROFILES = {
    "장난기 많고 길 설명에 서툴지만 남을 잘 챙긴다":"Playful and thoughtful, though terrible at giving directions.",
    "서울 하늘고 1학년 3반 짝. 오X워치 2부터 지원가로 플레이한다.":"Your desk partner in Class 1-3. She has played support since OX Watch 2.",
    "서울에서 학교를 다니며 주말마다 가족과 산책한다.":"Goes to school in Seoul and takes weekend walks with her family.",
    "하늘고 도서부에서 책을 정리한다.":"Shelves books at Haneul High as part of the library club.",
    "방과 후에는 동생과 빵집 일을 돕는다.":"Helps at a bakery with her younger sibling after school.",
    "붙임성이 좋고 뭐든 먼저 해 본다":"Outgoing and always first to try something new.",
    "차분하고 숫자에 강하다":"Calm and good with numbers.",
    "무심한 척하지만 세심하다":"More thoughtful than she lets on.",
    "빵집 일을 돕는다. 방송부에서 인터뷰를 맡았다.":"Helps at a bakery and hosts interviews for the broadcasting club.",
    "이사를 자주 다녔다. 소리를 녹음하고 편집한다.":"Moved around a lot growing up. Records and edits sound.",
    "동생과 함께 동네를 돌아다니며 지도를 그린다.":"Maps the neighborhood with her younger sibling.",
}
PROFILES.update(zip(rw_persona._TRAITS,TRAITS))
for i, group in enumerate(rw_persona._SPEECH):
    for _, sample, _ in group:
        PROFILES[sample] = DETAILS[i]
CLUBS = {"방송부":"Broadcasting", "도서부":"Library club", "사진부":"Photography",
         "신문부":"School paper", "체육부":"Athletics", "미술부":"Art club"}


def gift(index):
    return GIFTS[index][0]


def hobby(text):
    return HOBBIES.get(text,text)


def register():
    import rw_life as life
    import rw
    import rw_extra
    data = {**HOBBIES, **PROFILES, **CLUBS}
    for i, (item, description) in enumerate(GIFTS):
        title = life.GIFTS[i][0]
        data[title] = item
        data[life.GIFT_INFO[i]] = description
        data[life._CATALOG[i][5]] = "Thanks for the " + item.lower() + "! " + (
            "How did you know I wanted one?", "I'm bringing it to school tomorrow.",
            "You really did remember what I said.", "I can't wait to try it.")[i % 4]
    for slug, value in {**rw.PLACES, **rw_extra.PLACES}.items():
        data[value] = rw_locale.PLACES[slug]
    return data
