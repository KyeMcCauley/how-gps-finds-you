# How GPS Finds You - lessons and mini-simulations
from browser import document, window
import random

# only touch saved data when the browser allows it
CAN_SAVE = window.navigator.cookieEnabled
if CAN_SAVE:
    from browser.local_storage import storage

LAST = 16
STARS = 14


# ---------- small helpers ----------
def button(name, label):
    return "<button id='" + name + "'>" + label + "</button>"


def slider(name, label, low, high, value):
    text = "<label>" + label + ": <b id='" + name + "_v'>" + str(value) + "</b></label>"
    text += "<input type='range' id='" + name + "' min='" + str(low) + "'"
    text += " max='" + str(high) + "' value='" + str(value) + "'>"
    return text


def bar(label, percent):
    text = "<div class='row'><span class='name'>" + label + "</span>"
    text += "<span class='track'><span class='fill' style='width:" + str(round(percent)) + "%'></span></span>"
    text += "<span class='num'>" + str(round(percent)) + "%</span></div>"
    return text


def read(name):
    value = int(document[name].value)
    document[name + "_v"].text = str(value)
    return value


def show(name, text):
    document[name].html = text


def on(name, kind, function):
    document[name].bind(kind, function)


def put(name, value):
    document["bar"].attrs["data-" + name] = str(value)


def get(name):
    return document["bar"].attrs["data-" + name]


def number_of(name):
    return int(get(name))


def add(name, amount):
    put(name, number_of(name) + amount)


def save(key, value):
    if CAN_SAVE:
        storage["gps_" + key] = str(value)


def load(key, other):
    if CAN_SAVE:
        return storage.get("gps_" + key, other)
    return other


def commas(number):
    if number < 1000:
        return str(number)
    rest = number % 1000
    text = ""
    if rest < 100:
        text += "0"
    if rest < 10:
        text += "0"
    return commas(number // 1000) + "," + text + str(rest)


def dollars(value):
    cents = round(value * 100)
    sign = ""
    if cents < 0:
        sign = "-"
        cents = -cents
    rest = cents % 100
    text = sign + "$" + commas(cents // 100) + "."
    if rest < 10:
        text += "0"
    return text + str(rest)


def more(title, text):
    return "<details><summary>" + title + "</summary><p>" + text + "</p></details>"


def stat(big, small):
    return "<div><b>" + big + "</b>" + small + "</div>"


def mission(key, text):
    box = "<div id='mission' class='mission"
    if get("star_" + key) == "1":
        box += " done'><span id='mstar'>&#10003; Goal reached: </span>"
    else:
        box += "'><span id='mstar'>Goal: </span>"
    return box + text + "</div>"


def win(key):
    if get("star_" + key) != "1":
        put("star_" + key, 1)
        add("stars", 1)
        save("star_" + key, 1)
        count_stars()
        confetti()
    document["mission"].class_name = "mission done"
    document["mstar"].html = "&#10003; Goal reached: "


# ---------- math helpers (no imports needed) ----------
def positive(x):
    if x < 0:
        return -x
    return x


def sine(deg):
    # a close fit to sine for any whole or half degree
    deg = deg % 360
    sign = 1
    if deg >= 180:
        deg = deg - 180
        sign = -1
    top = 4 * deg * (180 - deg)
    return sign * top / (40500 - deg * (180 - deg))


def cosine(deg):
    return sine(deg + 90)


def root(x):
    return x ** 0.5


def dist(x1, y1, x2, y2):
    return root((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2))


def fnumber(name):
    return float(get(name))


def circle(x, y, r, kind):
    return "<circle class='" + kind + "' cx='" + str(round(x, 1)) + "' cy='" + str(round(y, 1)) + "' r='" + str(round(r, 1)) + "'/>"


def words(x, y, text):
    return "<text x='" + str(round(x)) + "' y='" + str(round(y)) + "'>" + text + "</text>"


# ---------- chapter names ----------
def mission_key(number):
    if number == 0:
        return "circle"
    if number == 1:
        return "two"
    if number == 2:
        return "three"
    if number == 3:
        return "time"
    if number == 4:
        return "clock"
    if number == 5:
        return "four"
    if number == 6:
        return "geom"
    if number == 7:
        return "sky"
    if number == 8:
        return "air"
    if number == 9:
        return "relat"
    if number == 10:
        return "smooth"
    if number == 11:
        return "first"
    if number == 12:
        return "myth"
    return "quiz"


def page_key(number):
    if number == 0 or number == 15:
        return ""
    return mission_key(number - 1)


def chapter_name(number):
    if number == 0:
        return "Start"
    elif number == 1:
        return "One distance is not enough"
    elif number == 2:
        return "Two towers"
    elif number == 3:
        return "Three towers"
    elif number == 4:
        return "Time becomes distance"
    elif number == 5:
        return "The clock problem"
    elif number == 6:
        return "Why four satellites"
    elif number == 7:
        return "Satellite geometry"
    elif number == 8:
        return "A blocked sky"
    elif number == 9:
        return "Slowed by the air"
    elif number == 10:
        return "Einstein in your pocket"
    elif number == 11:
        return "Smoothing the dot"
    elif number == 12:
        return "The first fix"
    elif number == 13:
        return "Myth or fact"
    elif number == 14:
        return "Final quiz"
    return "The big picture"


def part(number):
    if number == 0:
        return "Welcome"
    elif number <= 4:
        return "Part 1: Finding a spot"
    elif number <= 8:
        return "Part 2: Getting precise"
    elif number <= 12:
        return "Part 3: Fixing the errors"
    return "Part 4: Show what you know"


# ---------- look and feel ----------
def banner(number):
    if number == 0:
        show("banner", "")
        return
    text = "<div class='banner'><span class='part'>" + part(number) + "</span>"
    text += "<span>Step " + str(number) + " of " + str(LAST - 1) + "</span></div>"
    show("banner", text)


def count_stars():
    document["pill"].html = "&#10003; " + get("stars") + "<small>/" + str(STARS) + "</small>"


def confetti():
    show("fx", "")


def yes_no(name):
    if get(name) == "1":
        return "Yes"
    return "Not yet"


def box(x, y, width, height, label):
    text = "<rect class='cell' x='" + str(x) + "' y='" + str(y) + "' width='" + str(width) + "' height='" + str(height) + "' rx='6'/>"
    text += "<text x='" + str(x + width / 2) + "' y='" + str(y + height / 2 + 4) + "'>" + label + "</text>"
    return text


def meter(label, value, scale):
    width = value * scale
    if width > 100:
        width = 100
    text = "<div class='row'><span class='name'>" + label + "</span>"
    text += "<span class='track'><span class='fill' style='width:" + str(round(width)) + "%'></span></span>"
    text += "<span class='num'>" + str(round(value, 1)) + " m</span></div>"
    return text


# ---------- start and menu ----------
def start_page():
    text = "<div class='route'><span class='eta'>15 min</span><span>" + str(LAST - 1) + " steps, " + str(STARS) + " goals</span></div>"
    text += "<h1>How does your phone know exactly where you are?</h1>"
    text += "<p class='big'>Follow a radio signal from a satellite 20,000 km up and see how a stopwatch turns into a dot on your map.</p>"
    text += "<p class='note'>Your route:</p>"
    for number in range(1, LAST):
        if part(number) != part(number - 1):
            text += "<h3>" + part(number) + "</h3>"
        text += "<div class='toc'><span>" + str(number) + "</span><span>" + chapter_name(number) + "</span></div>"
    text += button("menu2", "Jump to a chapter")
    text += "<p class='note'>Every number here is a simplified toy for learning. Real GPS uses the same ideas with much more detail.</p>"
    return text


def show_menu():
    text = "<h2>Chapters</h2><p class='note'>Jump to any step. A check marks a finished goal.</p>"
    for number in range(LAST):
        if part(number) != part(number - 1) and number > 0:
            text += "<h3>" + part(number) + "</h3>"
        star = ""
        key = page_key(number)
        if key != "":
            if get("star_" + key) == "1":
                star = "<span class='won'>&#10003;</span>"
            else:
                star = "<span class='todo'>&#9675;</span>"
        text += "<button class='item tile' id='c" + str(number) + "' value='" + str(number) + "'>"
        text += "<span class='mini'>" + str(number) + "</span><span class='name2'>" + chapter_name(number) + "</span>" + star + "</button>"
    text += button("wipe", "Erase my stars")
    show("banner", "")
    show("app", text)
    document["where"].text = "Choose a step"
    for number in range(LAST):
        on("c" + str(number), "click", jump)
    on("wipe", "click", wipe)
    document["scroll"].scrollTop = 0


def menu_page(event):
    show_menu()


def jump(event):
    put("page", event.currentTarget.value)
    draw()


def load_stars():
    put("stars", 0)
    for number in range(STARS):
        key = mission_key(number)
        put("star_" + key, load("star_" + key, "0"))
        if get("star_" + key) == "1":
            add("stars", 1)


def wipe(event):
    for number in range(STARS):
        save("star_" + mission_key(number), 0)
    load_stars()
    count_stars()
    show_menu()


# ---------- 1: one distance ----------
def circle_page():
    put("marks", 0)
    text = "<h2>One distance is not enough</h2>"
    text += "<p>A tower tells you that you are exactly 70 km away from it. That helps, but it does not say <i>where</i>. You could be north of it, south of it, or anywhere else at that distance.</p>"
    text += "<p>All the spots at one distance make a <b>circle</b> around the tower.</p>"
    text += slider("ang", "Where on the circle (degrees)", 0, 359, 20)
    text += button("mark", "Mark this spot")
    text += "<div id='out'></div>"
    text += more("Where do the towers come from?", "In real GPS the towers are satellites, and the distance comes from timing a radio signal. You get there in chapter 4. For now, pretend each distance is simply known.")
    text += mission("circle", "Mark 3 different spots that all fit the same distance.")
    return text


def circle_view(message):
    angle = read("ang")
    svg = "<svg viewBox='0 0 300 200'>" + circle(150, 100, 70, "ring") + circle(150, 100, 5, "tw")
    svg += words(150, 118, "tower")
    for i in range(1, number_of("marks") + 1):
        a = number_of("a" + str(i))
        svg += circle(150 + 70 * cosine(a), 100 - 70 * sine(a), 5, "me")
    svg += circle(150 + 70 * cosine(angle), 100 - 70 * sine(angle), 8, "ghost") + "</svg>"
    text = svg + "<div class='stats'>" + stat(str(number_of("marks")) + " of 3", "spots marked") + stat("70 km", "from the tower") + "</div>" + message
    show("out", text)


def angle_changed(event):
    circle_view("")


def mark_spot(event):
    angle = read("ang")
    count = number_of("marks")
    if count >= 3:
        circle_view("<p class='good'>You already marked three. Every point on the circle fits the same distance.</p>")
        return
    near = False
    for i in range(1, count + 1):
        gap = positive(angle - number_of("a" + str(i)))
        if gap > 180:
            gap = 360 - gap
        if gap < 30:
            near = True
    if near:
        circle_view("<p class='bad'>Too close to a spot you already marked. Slide further around the circle.</p>")
        return
    put("a" + str(count + 1), angle)
    put("marks", count + 1)
    if count + 1 == 3:
        win("circle")
        circle_view("<p class='good'>Three spots, one distance. One tower cannot tell them apart.</p>")
    else:
        circle_view("<p>Marked. Pick another place on the circle.</p>")


# ---------- 2: two towers ----------
AX = 80
AY = 120
BX = 220
BY = 80
YOU_X = 140
YOU_Y = 60
GOAL_A = 85
GOAL_B = 82


def cross_count(ra, rb):
    d = dist(AX, AY, BX, BY)
    a = (ra * ra - rb * rb + d * d) / (2 * d)
    h2 = ra * ra - a * a
    if h2 < 0:
        return 0
    h = root(h2)
    mx = AX + a * (BX - AX) / d
    my = AY + a * (BY - AY) / d
    px = -(BY - AY) / d
    py = (BX - AX) / d
    put("x1", mx + h * px)
    put("y1", my + h * py)
    put("x2", mx - h * px)
    put("y2", my - h * py)
    if h < 0.5:
        return 1
    return 2


def two_page():
    text = "<h2>Two towers</h2>"
    text += "<p>A second tower gives a second circle. The blue dot is where you really are. Slide each distance until its circle passes through you.</p>"
    text += slider("ra", "Distance from tower A (km)", 30, 140, 60)
    text += slider("rb", "Distance from tower B (km)", 30, 140, 60)
    text += button("check2", "Check")
    text += "<div id='out'></div>"
    text += more("Why two crossings?", "Two circles that overlap always cross in two places. One is you. The other is a mirror image of you on the far side of the line between the towers.")
    text += mission("two", "Make both circles pass through the blue dot, then press Check.")
    return text


def two_view(message):
    ra = read("ra")
    rb = read("rb")
    count = cross_count(ra, rb)
    svg = "<svg viewBox='0 0 300 200'>" + circle(AX, AY, ra, "ring") + circle(BX, BY, rb, "ring2")
    svg += circle(AX, AY, 4, "tw") + words(AX, AY + 16, "A")
    svg += circle(BX, BY, 4, "tw") + words(BX, BY + 16, "B")
    if count > 0:
        svg += circle(fnumber("x1"), fnumber("y1"), 3, "tw")
        svg += circle(fnumber("x2"), fnumber("y2"), 3, "tw")
    svg += circle(YOU_X, YOU_Y, 6, "me") + words(YOU_X, YOU_Y - 10, "you") + "</svg>"
    text = svg + "<div class='stats'>" + stat(str(count), "crossing points") + stat(str(round(dist(AX, AY, YOU_X, YOU_Y))) + " km", "A to you, really") + "</div>" + message
    show("out", text)


def two_changed(event):
    two_view("")


def check_two(event):
    ra = read("ra")
    rb = read("rb")
    miss_a = positive(ra - GOAL_A)
    miss_b = positive(rb - GOAL_B)
    if miss_a <= 4 and miss_b <= 4:
        win("two")
        two_view("<p class='good'>Both circles pass through you. They cross in two places though, and the second one is your mirror twin. Two towers cannot tell which is you.</p>")
    else:
        two_view("<p class='bad'>Circle A misses you by about " + str(miss_a) + " km and circle B by about " + str(miss_b) + " km.</p>")


# ---------- 3: three towers ----------
CX = 60
CY = 40
TWIN_X = 163
TWIN_Y = 139


def three_page():
    put("c_on", 0)
    text = "<h2>Three towers</h2>"
    text += "<p>With two towers you are stuck with two possible spots. A third tower settles it. Only one spot sits on all three circles.</p>"
    text += button("addc", "Add tower C")
    text += button("locate", "Locate me")
    text += "<div id='out'></div>"
    text += more("Is this triangulation?", "People often call it that. Strictly, triangulation uses angles. GPS uses distances, and that is called trilateration. The circles are the whole idea.")
    text += more("Is a third tower always enough?", "In a flat map, yes, as long as the three towers are not in a straight line. GPS works in three dimensions and has an extra unknown, so it needs one more satellite. Chapter 6 explains.")
    text += mission("three", "Add tower C, then press Locate me.")
    return text


def three_view(message):
    svg = "<svg viewBox='0 0 300 200'>" + circle(AX, AY, dist(AX, AY, YOU_X, YOU_Y), "ring") + circle(BX, BY, dist(BX, BY, YOU_X, YOU_Y), "ring2")
    svg += circle(AX, AY, 4, "tw") + words(AX, AY + 16, "A") + circle(BX, BY, 4, "tw") + words(BX, BY + 16, "B")
    if get("c_on") == "1":
        svg += circle(CX, CY, dist(CX, CY, YOU_X, YOU_Y), "ring3") + circle(CX, CY, 4, "tw") + words(CX, CY + 16, "C")
    svg += circle(TWIN_X, TWIN_Y, 6, "twin") + words(TWIN_X, TWIN_Y + 18, "twin")
    svg += circle(YOU_X, YOU_Y, 6, "me") + words(YOU_X, YOU_Y - 10, "you") + "</svg>"
    show("out", svg + message)


def add_c(event):
    put("c_on", 1)
    three_view("<p>Tower C added. Its circle passes through you and misses the twin.</p>")


def locate(event):
    if get("c_on") == "1":
        win("three")
        three_view("<p class='good'>One spot is on all three circles. That is you.</p>")
    else:
        three_view("<p class='bad'>Two spots fit, you or your twin. Add tower C to tell them apart.</p>")


# ---------- 4: time becomes distance ----------
def time_page():
    text = "<h2>Time becomes distance</h2>"
    text += "<p>A GPS satellite broadcasts the time it sent its message. Your phone notes the time it arrived. The difference, multiplied by the speed of light, is the distance.</p>"
    text += "<p class='note'>Radio waves cover about 299.8 km every millisecond.</p>"
    text += slider("ms", "Signal travel time (milliseconds)", 40, 120, 90)
    text += button("check4", "Check")
    text += "<div id='out'></div>"
    text += more("Why so small a time?", "The satellites orbit about 20,200 km above the ground. At the speed of light, that trip takes about two thirds of a tenth of a second.")
    text += mission("time", "Set the travel time for a satellite straight overhead, 20,200 km away (within 300 km).")
    return text


def time_view(message):
    ms = read("ms")
    km = round(ms * 299.792)
    y = 178 - km / 250
    svg = "<svg viewBox='0 0 300 200'>" + circle(150, 210, 32, "cell")
    svg += "<line class='ray' x1='150' y1='178' x2='150' y2='" + str(round(y)) + "'/>"
    svg += circle(150, 178, 4, "me") + circle(150, y, 6, "tw")
    svg += "<text x='170' y='" + str(round(y + 4)) + "' style='text-anchor:start'>satellite</text>"
    svg += "<text x='170' y='182' style='text-anchor:start'>you</text></svg>"
    text = svg + "<div class='stats'>" + stat(str(ms) + " ms", "travel time") + stat(commas(km) + " km", "distance") + "</div>" + message
    show("out", text)


def time_changed(event):
    time_view("")


def check_time(event):
    ms = read("ms")
    km = round(ms * 299.792)
    miss = positive(km - 20200)
    if miss <= 300:
        win("time")
        time_view("<p class='good'>That works. Notice that 1 ms of error is 300 km of error, so GPS needs very precise clocks.</p>")
    elif km > 20200:
        time_view("<p class='bad'>That is " + commas(miss) + " km too far. Try a shorter time.</p>")
    else:
        time_view("<p class='bad'>That is " + commas(miss) + " km too close. Try a longer time.</p>")


# ---------- 5: the clock problem ----------
CLOCK_ERROR = 30


def clock_page():
    text = "<h2>The clock problem</h2>"
    text += "<p>So far every distance was perfect. In real life each one is the signal's travel time times the speed of light, and your phone's cheap clock is a little off. That makes <b>every</b> circle too big by the <b>same</b> amount.</p>"
    text += "<p>Here the clock is off by 100 millionths of a second, which adds 30 km to each circle. Shrink them all by the same amount until they meet in one point.</p>"
    text += slider("shrink", "Shrink every circle by (km)", 0, 60, 0)
    text += button("check5", "Check")
    text += "<div id='out'></div>"
    text += more("How big is the real problem?", "Light travels about 300 m in a microsecond. A clock that is off by a thousandth of a second would push every circle out by 300 km. Satellites carry atomic clocks, but your phone does not, so it solves for its own clock error. The amount the circles must shrink is that error.")
    text += mission("clock", "Shrink the circles until all three meet at one point, then press Check.")
    return text


def clock_view(message):
    shrink = read("shrink")
    svg = "<svg viewBox='0 0 300 200'>"
    svg += circle(AX, AY, dist(AX, AY, YOU_X, YOU_Y) + CLOCK_ERROR - shrink, "ring")
    svg += circle(BX, BY, dist(BX, BY, YOU_X, YOU_Y) + CLOCK_ERROR - shrink, "ring2")
    svg += circle(CX, CY, dist(CX, CY, YOU_X, YOU_Y) + CLOCK_ERROR - shrink, "ring3")
    svg += circle(AX, AY, 4, "tw") + circle(BX, BY, 4, "tw") + circle(CX, CY, 4, "tw")
    svg += words(AX, AY + 16, "A") + words(BX, BY + 16, "B") + words(CX, CY + 16, "C")
    svg += circle(YOU_X, YOU_Y, 6, "me") + words(YOU_X, YOU_Y - 10, "you") + "</svg>"
    gap = positive(shrink - CLOCK_ERROR)
    if gap <= 2:
        verdict = "The circles meet in one point."
    elif shrink < CLOCK_ERROR:
        verdict = "The circles overlap in a messy patch. They are still too big."
    else:
        verdict = "The circles no longer meet. They are too small."
    text = svg + "<div class='stats'>" + stat(str(shrink) + " km", "shrunk") + stat(str(gap) + " km", "off from the best fit") + "</div><p>" + verdict + "</p>" + message
    show("out", text)


def clock_changed(event):
    clock_view("")


def check_clock(event):
    shrink = read("shrink")
    if positive(shrink - CLOCK_ERROR) <= 2:
        win("clock")
        clock_view("<p class='good'>All three circles meet at your spot. The amount you shrank them by, 30 km, is your clock error: 100 microseconds. Your phone solves for it the same way.</p>")
    else:
        clock_view("<p class='bad'>Not yet. Keep shrinking or growing until the three circles touch at a single point.</p>")


# ---------- 6: why four satellites ----------
def four_page():
    text = "<h2>Why four satellites</h2>"
    text += "<p>In the real world you need to find three things: east, north and up. Your bad phone clock adds a fourth unknown. Each satellite gives one clue, so you need at least four. In 3D each distance is a <b>sphere</b> instead of a circle, and the fourth sphere also exposes the clock error.</p>"
    text += slider("sats", "Satellites in view", 1, 8, 2)
    text += button("solve", "Solve")
    text += "<div id='out'></div>"
    text += more("What about more than four?", "Extra satellites do not fix more unknowns, but they let the phone average out small errors. Real phones often use eight or more.")
    text += mission("four", "Pick the fewest satellites that can solve everything, then press Solve.")
    return text


def four_view(message):
    n = read("sats")
    svg = "<svg viewBox='0 0 300 170'>" + words(150, 20, "what you need to find")
    svg += box(15, 30, 62, 34, "east") + box(83, 30, 62, 34, "north") + box(151, 30, 62, 34, "up") + box(219, 30, 62, 34, "clock")
    svg += words(150, 100, "what you have: one distance each")
    for i in range(n):
        svg += "<rect class='bar' x='" + str(15 + i * 34) + "' y='112' width='28' height='28' rx='4'/>"
    svg += "</svg>"
    if n < 4:
        verdict = "Not enough clues. Many answers still fit."
    elif n == 4:
        verdict = "Exactly enough: four clues, four unknowns."
    else:
        verdict = "More than enough. The extras help average out noise."
    text = svg + "<div class='stats'>" + stat(str(n), "clues") + stat("4", "unknowns") + "</div><p>" + verdict + "</p>" + message
    show("out", text)


def four_changed(event):
    four_view("")


def solve_it(event):
    n = read("sats")
    if n == 4:
        win("four")
        four_view("<p class='good'>Solved. Four satellites fix east, north, up and the clock error.</p>")
    elif n < 4:
        four_view("<p class='bad'>Not solved. Four unknowns need at least four clues.</p>")
    else:
        four_view("<p class='bad'>That works, but it is not the fewest. Try fewer.</p>")


# ---------- 7: satellite geometry ----------
def geom_error(angle):
    return 10 / sine(angle)


def geom_page():
    put("g_good", 0)
    put("g_bad", 0)
    text = "<h2>Satellite geometry</h2>"
    text += "<p>Every distance has a little noise, say 10 m. Where the circles cross matters a lot. If two crossings meet at a right angle, you get a sharp point. If they meet at a shallow angle, the point smears into a long blob.</p>"
    text += slider("gang", "Angle between two satellites, seen from you (degrees)", 6, 174, 90)
    text += button("measure", "Measure")
    text += "<div id='out'></div>"
    text += more("What does this mean for the real sky?", "A phone does best when the satellites are spread around the sky. Four satellites bunched in one patch give a poor fix even though the phone says it can see four. Engineers call this the dilution of precision.")
    text += mission("geom", "Get an error of 15 m or less, then one of 50 m or more, pressing Measure each time.")
    return text


def geom_view(message):
    angle = read("gang")
    error = geom_error(angle)
    half = angle // 2
    sx = 120 * sine(half)
    sy = 120 * cosine(half)
    svg = "<svg viewBox='0 0 300 200'>"
    svg += "<line class='ray' x1='150' y1='175' x2='" + str(round(150 - sx)) + "' y2='" + str(round(175 - sy)) + "'/>"
    svg += "<line class='ray' x1='150' y1='175' x2='" + str(round(150 + sx)) + "' y2='" + str(round(175 - sy)) + "'/>"
    radius = error / 2
    if radius > 70:
        radius = 70
    svg += circle(150, 175, radius, "blob") + circle(150, 175, 4, "me")
    svg += circle(150 - sx, 175 - sy, 6, "tw") + circle(150 + sx, 175 - sy, 6, "tw") + "</svg>"
    text = svg + "<div class='stats'>" + stat(str(angle) + " deg", "between them") + stat(str(round(error)) + " m", "position error") + "</div>" + message
    show("out", text)


def geom_changed(event):
    geom_view("")


def measure(event):
    angle = read("gang")
    error = geom_error(angle)
    if error <= 15:
        put("g_good", 1)
    if error >= 50:
        put("g_bad", 1)
    geom_view("<p class='note'>15 m or less: " + yes_no("g_good") + ". 50 m or more: " + yes_no("g_bad") + ".</p>")
    if get("g_good") == "1" and get("g_bad") == "1":
        win("geom")


# ---------- 8: a blocked sky ----------
def elevation(i):
    return (i * 29) % 77 + 8


def count_visible(mask):
    count = 0
    for i in range(12):
        if elevation(i) > mask:
            count += 1
    return count


def sky_page():
    put("s_lost", 0)
    put("s_open", 0)
    text = "<h2>A blocked sky</h2>"
    text += "<p>Twelve satellites are above the horizon. Tall buildings, hills and trees hide the ones that sit low in the sky. You need at least four in view.</p>"
    text += slider("mask", "Height of the buildings around you (degrees)", 0, 80, 20)
    text += button("checksky", "Check my fix")
    text += "<div id='out'></div>"
    text += more("Why do phones struggle downtown?", "Streets between tall buildings are called urban canyons. Besides hiding satellites, the walls bounce signals, so the phone can hear a copy that took a longer path. That adds more error.")
    text += mission("sky", "Lose your fix (fewer than 4 satellites), then find open sky with 8 or more.")
    return text


def sky_view(message):
    mask = read("mask")
    top = 170 - mask * 1.9
    svg = "<svg viewBox='0 0 300 190'>"
    svg += "<rect class='wall' x='0' y='" + str(round(top)) + "' width='300' height='" + str(round(170 - top)) + "'/>"
    svg += "<line class='ref' x1='0' y1='170' x2='300' y2='170'/>"
    for i in range(12):
        e = elevation(i)
        kind = "lost"
        if e > mask:
            kind = "ok"
        svg += circle(20 + i * 24, 170 - e * 1.9, 6, kind)
    svg += words(150, 186, "bottom: horizon, top: overhead") + "</svg>"
    seen = count_visible(mask)
    fix = "No"
    if seen >= 4:
        fix = "Yes"
    text = svg + "<div class='stats'>" + stat(str(seen), "satellites in view") + stat(fix, "position fix") + "</div>" + message
    show("out", text)


def sky_changed(event):
    sky_view("")


def check_sky(event):
    seen = count_visible(read("mask"))
    if seen < 4:
        put("s_lost", 1)
    if seen >= 8:
        put("s_open", 1)
    sky_view("<p class='note'>Lost the fix: " + yes_no("s_lost") + ". Open sky: " + yes_no("s_open") + ".</p>")
    if get("s_lost") == "1" and get("s_open") == "1":
        win("sky")


# ---------- 9: slowed by the air ----------
def air_page():
    put("a_one", 0)
    put("a_two", 0)
    text = "<h2>Slowed by the air</h2>"
    text += "<p>Radio waves do not travel at full speed through the layer of charged particles high above the ground, called the <b>ionosphere</b>. The signal arrives late, so the distance looks too long. Sunny, active days make it worse.</p>"
    text += slider("sun", "Solar activity", 0, 100, 60)
    text += "<div id='out'></div>"
    text += button("one", "Measure with one frequency")
    text += button("two", "Measure with two frequencies")
    text += more("How do two frequencies help?", "The delay depends on the radio frequency in a known way. Receive two frequencies and compare their arrival times. The difference reveals the delay, which the phone then subtracts.")
    text += mission("air", "Set solar activity to 70 or more, then measure both ways.")
    return text


def air_error_one(sun):
    return 3 + sun * 0.37


def air_error_two(sun):
    return 0.5 + sun * 0.004


def air_view(message):
    sun = read("sun")
    svg = "<svg viewBox='0 0 300 120'>"
    svg += "<rect x='0' y='35' width='300' height='35' style='fill:#00E640;opacity:" + str(round(0.08 + sun * 0.004, 2)) + "'/>"
    svg += "<line class='ray' x1='150' y1='10' x2='150' y2='105'/>" + circle(150, 10, 6, "tw") + circle(150, 105, 4, "me")
    svg += "<text x='235' y='56'>ionosphere</text></svg>"
    text = svg + meter("one freq", air_error_one(sun), 2.5) + meter("two freq", air_error_two(sun), 2.5) + message
    show("out", text)


def air_changed(event):
    air_view("")


def measure_one(event):
    sun = read("sun")
    if sun >= 70:
        put("a_one", 1)
    air_view("<p class='note'>With one frequency you are off by " + str(round(air_error_one(sun), 1)) + " m. Active days checked: one frequency " + yes_no("a_one") + ", two frequencies " + yes_no("a_two") + ".</p>")
    finish_air()


def measure_two(event):
    sun = read("sun")
    if sun >= 70:
        put("a_two", 1)
    air_view("<p class='note'>With two frequencies you are off by " + str(round(air_error_two(sun), 1)) + " m. Active days checked: one frequency " + yes_no("a_one") + ", two frequencies " + yes_no("a_two") + ".</p>")
    finish_air()


def finish_air():
    if get("a_one") == "1" and get("a_two") == "1":
        win("air")


# ---------- 10: relativity ----------
def relat_page():
    put("days", 0)
    put("corr", 0)
    put("r_big", 0)
    text = "<h2>Einstein in your pocket</h2>"
    text += "<p>Two effects change how fast a satellite clock ticks. Weaker gravity up there speeds it up, and its fast motion slows it down. The net result is that the clock gains about <b>38 microseconds every day</b>.</p>"
    text += "<p>That sounds tiny, but each microsecond is 300 m of error.</p>"
    text += button("nextday", "Next day")
    text += button("togglecorr", "Turn correction on")
    text += button("resetr", "Reset")
    text += "<div id='out'></div>"
    text += more("Is this really used?", "Yes. The satellites' clocks are deliberately set to tick slightly slow before launch, so that in orbit they match clocks on the ground. Without that, GPS would drift by about 11 km a day.")
    text += mission("relat", "Let the error pass 100 km, then turn the correction on.")
    return text


def relat_view(message):
    days = number_of("days")
    error = days * 11.4
    if get("corr") == "0" and error >= 100:
        put("r_big", 1)
    svg = "<svg viewBox='0 0 300 190'><line class='ref' x1='20' y1='170' x2='290' y2='170'/>"
    points = ""
    for d in range(days + 1):
        points += str(20 + d * 9) + "," + str(round(170 - d * 11.4 * 0.45)) + " "
    svg += "<polyline class='line1' points='" + points + "'/>"
    if get("corr") == "1":
        svg += "<line class='line2' x1='20' y1='170' x2='" + str(20 + days * 9) + "' y2='170'/>"
    svg += words(150, 186, "days since the clocks started") + "</svg>"
    if get("corr") == "1":
        shown = "about 0 km"
    else:
        shown = str(round(error)) + " km"
    text = svg + "<div class='stats'>" + stat(str(days), "days") + stat(shown, "position error") + "</div>" + message
    show("out", text)
    if get("corr") == "1" and get("r_big") == "1":
        win("relat")


def next_day(event):
    if number_of("days") < 30:
        add("days", 1)
    relat_view("")


def toggle_corr(event):
    if get("corr") == "0":
        put("corr", 1)
        document["togglecorr"].text = "Turn correction off"
        relat_view("<p class='good'>Correction on. The clock is set to match the ground, so the error stays near zero.</p>")
    else:
        put("corr", 0)
        document["togglecorr"].text = "Turn correction on"
        relat_view("")


def reset_relat(event):
    put("days", 0)
    put("corr", 0)
    document["togglecorr"].text = "Turn correction on"
    relat_view("")


# ---------- 11: smoothing the dot ----------
def wobble(i):
    x = (i * 1103 + 12345) % 2147
    return (x * x % 2003) / 100.15 - 10


def true_y(i):
    return 140 - i * 1.5


def measured_y(i):
    return true_y(i) + wobble(i) * 2


def smooth_y(i, n):
    total = 0
    count = 0
    for k in range(n):
        j = i - k
        if j >= 0:
            total += measured_y(j)
            count += 1
    return total / count


def typical_error(n):
    total = 0
    for i in range(29):
        total += positive(smooth_y(i, n) - true_y(i)) / 2
    return total / 29


def smooth_page():
    text = "<h2>Smoothing the dot</h2>"
    text += "<p>Your phone gets a new fix every second, and each one is wrong by a few meters in a random direction. Averaging the last few fixes cancels some of the noise. But an average also lags behind when you move.</p>"
    text += slider("win", "Average of the last N fixes", 1, 15, 1)
    text += "<div id='out'></div>"
    text += button("lock", "Lock in")
    text += more("What are the dots?", "The dashed line is where you really walked, 1.5 m every second. White dots are raw fixes with up to 10 m of noise. The blue line is the smoothed track.")
    text += mission("smooth", "Pick a window where the typical error is under 2 m, then press Lock in.")
    return text


def smooth_view(message):
    n = read("win")
    svg = "<svg viewBox='0 0 300 180'><line class='ref' x1='10' y1='140' x2='290' y2='" + str(round(true_y(28))) + "'/>"
    points = ""
    for i in range(29):
        svg += circle(10 + i * 10, measured_y(i), 2.5, "late")
        points += str(10 + i * 10) + "," + str(round(smooth_y(i, n), 1)) + " "
    svg += "<polyline class='line1' points='" + points + "'/></svg>"
    error = typical_error(n)
    text = svg + "<div class='stats'>" + stat(str(n), "fixes averaged") + stat(str(round(error, 1)) + " m", "typical error") + "</div>" + message
    show("out", text)


def smooth_changed(event):
    smooth_view("")


def lock_in(event):
    n = read("win")
    error = typical_error(n)
    if error < 2:
        win("smooth")
        smooth_view("<p class='good'>Nicely balanced. Too short a window keeps the noise, and too long a window trails behind you.</p>")
    elif n < 4:
        smooth_view("<p class='bad'>Still too noisy. Average more fixes.</p>")
    else:
        smooth_view("<p class='bad'>Now the lag is hurting you. Try a shorter window.</p>")


# ---------- 12: the first fix ----------
def seconds_for(mode):
    if mode == 1:
        return 45
    elif mode == 2:
        return 28
    elif mode == 3:
        return 2
    return 4


def mode_name(mode):
    if mode == 1:
        return "Cold start"
    elif mode == 2:
        return "Warm start"
    elif mode == 3:
        return "Hot start"
    return "Assisted"


def mode_story(mode):
    if mode == 1:
        return "The phone knows nothing: no time, no place, no satellite orbits. It must listen to each satellite's slow broadcast, about 50 bits a second, to learn where that satellite is."
    elif mode == 2:
        return "The phone remembers roughly where and when it was, but its stored orbit data is old. It has to download fresh data."
    elif mode == 3:
        return "The phone had a fix a few minutes ago. It still has fresh orbit data, so it needs only a moment to lock on."
    return "The mobile network sends the orbit data and a rough position over the internet. The phone skips the slow broadcast."


def first_page():
    for mode in range(1, 5):
        put("f" + str(mode), 0)
    text = "<h2>The first fix</h2>"
    text += "<p>Switch on a phone and it does not know where any satellite is. Pick a way to start and see how long the first fix takes.</p>"
    text += button("m1", "Cold start") + button("m2", "Warm start") + button("m3", "Hot start") + button("m4", "Assisted start")
    text += "<div id='out'></div>"
    text += more("Does GPS need the internet?", "No. GPS works with no data connection at all. The internet only speeds up the first fix. Your phone only listens to the satellites and never sends anything to them.")
    text += mission("first", "Try all four ways of starting.")
    return text


def first_view(mode):
    text = "<p class='big'>" + mode_name(mode) + ": about " + str(seconds_for(mode)) + " s</p><p>" + mode_story(mode) + "</p>"
    for other in range(1, 5):
        secs = seconds_for(other)
        text += "<div class='row'><span class='name'>" + mode_name(other) + "</span>"
        text += "<span class='track'><span class='fill' style='width:" + str(secs * 2) + "%'></span></span>"
        text += "<span class='num'>" + str(secs) + " s</span></div>"
    tried = 0
    for other in range(1, 5):
        if get("f" + str(other)) == "1":
            tried += 1
    text += "<p class='note'>Tried " + str(tried) + " of 4. Times are typical and vary a lot.</p>"
    show("out", text)
    if tried == 4:
        win("first")


def try_mode(mode):
    put("f" + str(mode), 1)
    first_view(mode)


def start_cold(event):
    try_mode(1)


def start_warm(event):
    try_mode(2)


def start_hot(event):
    try_mode(3)


def start_assist(event):
    try_mode(4)


# ---------- quizzes ----------
def myth_page():
    put("question", 1)
    put("score", 0)
    put("final", 0)
    return "<h2>Myth or fact</h2><div id='quiz'></div>" + mission("myth", "Get all 5.")


def quiz_page():
    put("question", 1)
    put("score", 0)
    put("final", 1)
    return "<h2>Final quiz</h2><div id='quiz'></div>" + mission("quiz", "Score 7 or more out of 8.")


def total_questions():
    if get("final") == "1":
        return 8
    return 5


def ask(prompt, first, second, third):
    put("answered", 0)
    text = "<p class='note'>Question " + get("question") + " of " + str(total_questions()) + "</p><p class='big'>" + prompt + "</p>"
    text += "<button class='item' id='a1' value='1'>" + first + "</button>"
    text += "<button class='item' id='a2' value='2'>" + second + "</button>"
    if third != "":
        text += "<button class='item' id='a3' value='3'>" + third + "</button>"
    show("quiz", text + "<div id='result'></div>")
    on("a1", "click", choose)
    on("a2", "click", choose)
    if third != "":
        on("a3", "click", choose)


def set_answer(number, why):
    put("right", number)
    put("reason", why)


def myth_question():
    question = number_of("question")
    if question == 1:
        ask("GPS satellites track your phone and know where you are.", "Myth", "Fact", "")
        set_answer(1, "Satellites only broadcast. Your phone listens and works out its own position, and it never sends anything back.")
    elif question == 2:
        ask("Your phone needs an internet connection to get a GPS fix.", "Myth", "Fact", "")
        set_answer(1, "GPS works with no data at all. The internet only helps the first fix arrive sooner.")
    elif question == 3:
        ask("If one satellite is very close and very accurate, it is enough to fix your position.", "Myth", "Fact", "")
        set_answer(1, "One distance only gives a circle, or a sphere in 3D. You need several satellites to narrow it down.")
    elif question == 4:
        ask("A clock error of one millionth of a second can move your position by hundreds of meters.", "Myth", "Fact", "")
        set_answer(2, "Radio waves cover about 300 m in a microsecond, so tiny timing errors become big distance errors.")
    else:
        ask("Without relativity corrections, GPS would drift by kilometers every day.", "Myth", "Fact", "")
        set_answer(2, "Satellite clocks gain about 38 microseconds a day, which is roughly 11 km of drift per day.")


def quiz_question():
    question = number_of("question")
    if question == 1:
        ask("One distance to a tower tells you that you are...", "Somewhere on a circle around it", "At the tower", "On a straight line to it")
        set_answer(1, "Every spot at that distance fits, and those spots form a circle.")
    elif question == 2:
        ask("Two overlapping circles cross at...", "One point", "Two points", "Every point on both")
        set_answer(2, "One crossing is you and the other is your mirror twin, so a third tower is needed.")
    elif question == 3:
        ask("How does a phone measure its distance to a satellite?", "A radar pulse bounces back", "Travel time of the signal times the speed of light", "It reads the satellite's height")
        set_answer(2, "The satellite stamps the time it sent the message, and the phone notes when it arrived.")
    elif question == 4:
        ask("About how far does 1 microsecond of clock error move you?", "3 millimeters", "300 meters", "300 kilometers")
        set_answer(2, "Light travels about 300 m in a microsecond.")
    elif question == 5:
        ask("Why does a phone need four satellites and not three?", "The fourth fixes the phone's clock error", "The fourth is a backup", "Three cannot reach the ground")
        set_answer(1, "East, north, up and the clock error are four unknowns, so it takes four clues.")
    elif question == 6:
        ask("Which set of satellites gives the best fix?", "Bunched together in one patch of sky", "Spread out across the sky", "All directly overhead")
        set_answer(2, "A wide spread makes the circles cross at a sharp angle, which shrinks the error blob.")
    elif question == 7:
        ask("What do two frequencies help correct?", "Delay from the ionosphere", "A blocked sky", "A dead battery")
        set_answer(1, "The delay depends on frequency, so comparing two lets the phone subtract it.")
    else:
        ask("Why is a hot start so quick?", "The phone is closer to the satellites", "The phone already holds fresh satellite orbit data", "It skips the timing step")
        set_answer(2, "It does not have to wait for the slow orbit broadcast.")


def next_question():
    final = get("final") == "1"
    score = number_of("score")
    if number_of("question") > total_questions():
        text = "<p class='big'>You scored " + str(score) + " out of " + str(total_questions()) + ".</p>" + button("again", "Try again")
        show("quiz", text)
        on("again", "click", retry)
        if final and score >= 7:
            win("quiz")
        if not final and score == 5:
            win("myth")
    elif final:
        quiz_question()
    else:
        myth_question()


def retry(event):
    put("question", 1)
    put("score", 0)
    next_question()


def choose(event):
    if get("answered") == "1":
        return
    put("answered", 1)
    choice = int(event.currentTarget.value)
    right = number_of("right")
    if choice == right:
        add("score", 1)
        event.currentTarget.class_name = "item yes"
        text = "<p class='good'>Correct. " + get("reason") + "</p>"
    else:
        event.currentTarget.class_name = "item no"
        document["a" + str(right)].class_name = "item yes"
        text = "<p class='bad'>Not quite. " + get("reason") + "</p>"
    show("result", text + button("onward", "Continue"))
    on("onward", "click", go_on)


def go_on(event):
    add("question", 1)
    next_question()


# ---------- the big picture ----------
def step_text(number):
    if number == 1:
        return "Each satellite broadcasts its position and the exact <b>time it sent</b> the message."
    elif number == 2:
        return "Your phone notes when each message <b>arrived</b>. Arrival minus send time, times the speed of light, gives a distance."
    elif number == 3:
        return "Each distance is a <b>circle</b> (a sphere in 3D) around a satellite. The circles cross at your spot."
    elif number == 4:
        return "<b>Four satellites</b> solve for east, north, up and your phone's clock error all at once."
    elif number == 5:
        return "Corrections remove the <b>air delay</b> and the <b>relativity</b> drift. Wide-spread satellites keep the error small."
    return "Fresh fixes arrive every second and get <b>smoothed</b>. <b>Time, measured very precisely, becomes place.</b>"


def end_page():
    put("step", 1)
    text = "<h2>The big picture</h2><p>Follow one fix step by step.</p><div id='out'></div>" + button("walk", "Next step")
    text += "<p class='big'>Stars: " + get("stars") + " of " + str(STARS) + "</p>"
    if number_of("stars") == STARS:
        text += "<div class='lamp lit'>Every challenge complete.</div>"
    else:
        text += "<p class='note'>Open the menu to find the ones you missed.</p>"
    text += "<p class='note'>Everything here is a simplified toy for learning.</p>"
    return text


def draw_steps():
    step = number_of("step")
    text = ""
    for number in range(1, step + 1):
        text += "<div class='step'><b>" + str(number) + "</b><span>" + step_text(number) + "</span></div>"
    show("out", text)
    document["walk"].disabled = step == 6


def next_step(event):
    if number_of("step") < 6:
        add("step", 1)
        draw_steps()


# ---------- page switching ----------
def draw():
    page = number_of("page")
    if page == 0:
        show("app", start_page())
        on("menu2", "click", menu_page)
    elif page == 1:
        show("app", circle_page())
        on("ang", "input", angle_changed)
        on("mark", "click", mark_spot)
        circle_view("")
    elif page == 2:
        show("app", two_page())
        on("ra", "input", two_changed)
        on("rb", "input", two_changed)
        on("check2", "click", check_two)
        two_view("")
    elif page == 3:
        show("app", three_page())
        on("addc", "click", add_c)
        on("locate", "click", locate)
        three_view("")
    elif page == 4:
        show("app", time_page())
        on("ms", "input", time_changed)
        on("check4", "click", check_time)
        time_view("")
    elif page == 5:
        show("app", clock_page())
        on("shrink", "input", clock_changed)
        on("check5", "click", check_clock)
        clock_view("")
    elif page == 6:
        show("app", four_page())
        on("sats", "input", four_changed)
        on("solve", "click", solve_it)
        four_view("")
    elif page == 7:
        show("app", geom_page())
        on("gang", "input", geom_changed)
        on("measure", "click", measure)
        geom_view("")
    elif page == 8:
        show("app", sky_page())
        on("mask", "input", sky_changed)
        on("checksky", "click", check_sky)
        sky_view("")
    elif page == 9:
        show("app", air_page())
        on("sun", "input", air_changed)
        on("one", "click", measure_one)
        on("two", "click", measure_two)
        air_view("")
    elif page == 10:
        show("app", relat_page())
        on("nextday", "click", next_day)
        on("togglecorr", "click", toggle_corr)
        on("resetr", "click", reset_relat)
        relat_view("")
    elif page == 11:
        show("app", smooth_page())
        on("win", "input", smooth_changed)
        on("lock", "click", lock_in)
        smooth_view("")
    elif page == 12:
        show("app", first_page())
        on("m1", "click", start_cold)
        on("m2", "click", start_warm)
        on("m3", "click", start_hot)
        on("m4", "click", start_assist)
    elif page == 13:
        show("app", myth_page())
        next_question()
    elif page == 14:
        show("app", quiz_page())
        next_question()
    else:
        show("app", end_page())
        on("walk", "click", next_step)
        draw_steps()

    save("page", page)
    document["progress"].style.width = str(page / (LAST - 1) * 100) + "%"
    if page == 0:
        document["where"].text = "Where to?"
    else:
        document["where"].text = chapter_name(page)
    document["back"].disabled = page == 0
    label = "Next"
    if page == 0:
        label = "Begin"
    if page == LAST - 1:
        label = "Start over"
    document["next"].text = label
    show("fx", "")
    banner(page)
    document["scroll"].scrollTop = 0


def go_next(event):
    put("page", (number_of("page") + 1) % LAST)
    draw()


def go_back(event):
    if number_of("page") > 0:
        add("page", -1)
        draw()


on("next", "click", go_next)
load_stars()
count_stars()
put("page", int(load("page", "0")) % LAST)
on("back", "click", go_back)
on("menu", "click", menu_page)
draw()
