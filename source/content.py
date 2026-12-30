"""All site copy. Edit here, then run: python source/build.py"""
import re
from math import pi

import drawings as d

# ---- facts taken from the existing Gayatri Industries website and catalogue ----
DOMAIN = "https://silicone.gayatriindustries.biz"
MAIN = "https://www.gayatriindustries.biz"
PHONE, TEL = "+91 74985 12982", "+917498512982"
EMAIL, FORM_EMAIL = "gayatriindustries82@yahoo.com", "gayatriind1982@gmail.com"
STREET = "Gala No. 5A, Arihant Industrial Estate, Dhumal Nagar, Valiv"
CITY, STATE, PIN, GST = "Vasai East", "Maharashtra", "401208", "27AQVPP3929L1ZV"
ADDRESS = f"{STREET}, {CITY}, {STATE} {PIN}"
HOURS, OPENS, CLOSES = "Monday to Saturday, 10\u00a0am to 7\u00a0pm", "10:00", "19:00"
WHATSAPP = "917498512982"  # country code and number, digits only
PROFILES = ["https://www.exportersindia.com/gayatri-industries-mumbai/", "https://www.indiamart.com/gayatri-industries-vasai/"]
MAP = "https://www.google.com/maps/search/?api=1&query=Gala+No.+5A,+Arihant+Industrial+Estate,+Dhumal+Nagar,+Valiv,+Vasai+East,+Maharashtra,+India"
PUBLISHED = UPDATED = "2026-12-30"  # on launch day set both; later, change only UPDATED

# Clamp flange diameters in mm. Each flange fits several tube sizes; the bore tells them apart.
# Inch rows: USA Lab and Eagle Fittings charts. DN rows: DIN 32676 series A.
CLAMPS = [
    (25, [("½ inch", 9.4), ("¾ inch", 15.7)]),
    (34, [("DN 10", 10), ("DN 15", 16), ("DN 20", 20)]),
    (50.5, [("1 inch", 22.1), ("1½ inch", 34.8), ("DN 25", 26), ("DN 32", 32), ("DN 40", 38)]),
    (64, [("2 inch", 47.5), ("DN 50", 50)]),
    (77.5, [("2½ inch", 60.2)]),
    (91, [("3 inch", 72.9), ("DN 65", 66)]),
    (106, [("DN 80", 81)]),
    (119, [("4 inch", 97.3), ("DN 100", 100)]),
    (167, [("6 inch", 146.8)]),
    (218, [("8 inch", 197.6)]),
]

SRC = {
    "eagle": ("Eagle Fittings, tri-clamp gaskets guide", "https://eaglefittings.com/blogs/news/tri-clamp-gaskets-guide"),
    "usalab": ("USA Lab, tri-clamp size and dimensions guide", "https://help.usalab.com/knowledge-base/tri-clamp-size-dimensions-guide"),
    "din": ("Sanitary Fittings, what is DIN 32676", "https://sanitaryfittings.us/what-is-din-32676"),
    "din2": ("Chelsey, tri-clamp size chart for DN 65 to DN 100", "https://chelseytr.com/en/resources/blog/tri-clamp-size-guide"),
    "marco": ("Marco Rubber, EPDM and silicone compared", "https://www.marcorubber.com/EPDM-vs-Silicone/material-type/7v21"),
    "ptfe": ("Precision Polymer Engineering, PTFE sanitary gaskets", "https://www.prepol.com/engineers-hub/whitepaper-rethink-your-ptfe-teflon-sanitary-gaskets"),
    "fda": ("21 CFR 177.2600, Cornell Legal Information Institute", "https://www.law.cornell.edu/cfr/text/21/177.2600"),
    "iso": ("ISO, ISO 9001:2026", "https://www.iso.org/quality-management/iso-9001-2026"),
    "usp": ("MD+DI, the importance of USP Class VI testing", "https://www.mddionline.com/testing/the-importance-of-usp-class-vi-testing"),
    "cure": ("Manufacturing Chemist, more than a cure for safe tubing", "https://manufacturingchemist.com/more-than-a-cure-for-safe-tubing-41492"),
    "ilc": ("ILC Dover, silicone tubing and biocompatibility", "https://www.ilcdover.com/2023/03/09/silicone-tubing-and-biocompatibility"),
    "wacker": ("Wacker, ELASTOSIL solid silicone rubber grades, with density", "https://www.wacker.com/h/en-us/medias/6858-EN.pdf"),
    "shore": ("Xometry, Shore A hardness scale", "https://xometry.com/resources/materials/shore-a-hardness-scale"),
    "shore2": ("Essentra Components, what is Shore hardness", "https://essentracomponents.com/en-gb/news/product-resources/whats-shore-hardness-and-why-should-you-care"),
}

DOCS_ANSWER = ("The word silicone on its own does not make a part food grade or pharma grade. That depends on the compound and its test reports, "
               "such as 21 CFR 177.2600 for repeated food contact or USP Class VI for biological reactivity. Tell us which report your process needs "
               "before you order, and we will tell you in writing what we can supply.")
TEMP_ANSWER = ("A standard silicone compound works from about -60 °C to 205 °C, according to Marco Rubber. The real limit for your part depends on the "
               "compound, the load on it and what it touches, so send us the working temperature with your enquiry.")
QTY_ANSWER = "We take trial lots through to bulk orders. Send the quantity you need now and the repeat volume you expect, and we quote on both."

PRODUCTS = [
    dict(
        slug="silicone-tubing", name="Silicone tubing", img="transparent-silicone-tubing",
        card="Transparent tube, white tube and coils, cut to length.",
        title="Silicone Tubing Manufacturer in Vasai, near Mumbai",
        desc="Silicone tubing made in Vasai East, Maharashtra. Transparent and white tube to your bore, wall and length, as cut pieces or coils. Trial lots to bulk.",
        lead="Gayatri Industries manufactures silicone tubing in Vasai East, Maharashtra. Choose transparent tube when you need to see the fluid, white tube in a range of bores and walls, or coils supplied by length. Give us the bore, the wall and the length, and we make to that size.",
        photos=[("transparent-silicone-tubing", "Transparent silicone tubes cut to length"), ("silicone-tubing-coil", "Coil of translucent silicone tubing"), ("white-silicone-tube", "White silicone tubes in several bores and wall thicknesses")],
        facts=[("Forms", "Transparent tube, white tube, coil"), ("Supplied as", "Cut pieces or by length"), ("Size", "To your bore, wall and length"), ("Hardness", "To your requirement"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.tube,
        measure=[("Bore", "The inside diameter. This decides flow and which fitting the tube grips."), ("Wall or outside diameter", 'Give either one. A thicker wall resists kinking and collapse. The <a href="silicone-tubing-size-chart.html">size chart</a> shows both, with weight per metre.'), ("Length", "Length of each piece, or total metres for a coil."), ("Fluid and temperature", "What runs through it, how hot, and for how long."), ("Pressure or pump", "Working pressure, vacuum, or a peristaltic pump that squeezes the tube.")],
        uses=["Fluid transfer in laboratories", "Food and beverage lines", "Pharmaceutical equipment", "Air lines and equipment plumbing"],
        limits="Plain silicone tube is soft and has no reinforcement, so treat it as transfer tube rather than pressure hose. Fuels, aromatic oils and caustic solutions attack silicone. It also lets gas through more easily than other rubbers.",
        faqs=[("How do I measure silicone tubing?", "Measure the bore and the outside diameter at a clean, square cut end, in millimetres. The wall is the outside diameter minus the bore, divided by two. A tube with an 8 mm bore and a 12 mm outside diameter has a 2 mm wall."),
              ("Is your silicone tubing food grade or medical grade?", DOCS_ANSWER), ("What temperature can silicone tubing take?", TEMP_ANSWER), ("What is the smallest quantity you make?", QTY_ANSWER)],
        guide="silicone-tubing-guide"),
    dict(
        slug="tc-gaskets", name="TC gaskets", img="tc-gaskets-moulded-sizes",
        card="Tri-clamp gaskets by inch or DN size, in silicone or rubber.",
        title="Silicone TC Gasket Manufacturer in Vasai, near Mumbai",
        desc="Silicone TC gaskets for tri-clamp fittings, made in Vasai East. Enter your flange width in mm to find the inch or DN size, then ask for a quote.",
        lead="A TC gasket seals the joint between two tri-clamp ferrules. Gayatri Industries manufactures TC gaskets in silicone and rubber for sanitary and process pipework. Order by inch size or DN size, or measure the flange and use the finder on this page.",
        photos=[("tc-gaskets-moulded-sizes", "Five moulded TC gaskets in different bores, showing the raised bead"), ("tc-gaskets-translucent", "Three translucent clamp gaskets"), ("tc-gaskets-bulk", "A production lot of small clear clamp gaskets")],
        facts=[("Material", "Silicone or rubber"), ("Sizes", "Inch and DN clamp sizes, or your sample"), ("Joint", "Tri-clamp, also called TC or tri-clover"), ("Hardness", "To your requirement"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.tc_gasket,
        measure=[("Flange width", "Straight across the flat face of the ferrule, in millimetres."), ("Bore", "The inside diameter of the pipe. Several sizes share one flange, and the bore tells them apart."), ("Thickness", "Measure an unused gasket if you have one. A used one is already compressed."), ("Standard", "Inch (ASME BPE) or DIN 32676. The equipment drawing usually says."), ("Cleaning cycle", "CIP chemicals, hot water or steam, with temperature and time.")],
        uses=["Pharmaceutical process lines", "Food and beverage processing", "Clamped pipe connections on skids and vessels", "Laboratory and pilot plant pipework"],
        limits="Silicone handles dry heat better than steam. If you sterilise the line with steam often, or run hot caustic through it, compare EPDM first. We make rubber gaskets too, so tell us the cycle and we will quote the material that suits it.",
        faqs=[("How do I find my TC gasket size?", "Measure straight across the flat face of the clamp ferrule in millimetres. A 25 mm face is ½ or ¾ inch, 50.5 mm is 1 or 1½ inch, 64 mm is 2 inch, 91 mm is 3 inch and 119 mm is 4 inch. Then measure the bore to separate sizes that share a flange."),
              ("Do 1 inch and 1½ inch clamps use the same gasket?", "No. They share the same 50.5 mm flange and the same clamp, but the bore differs. A 1 inch gasket has a bore near 22 mm and a 1½ inch gasket has a bore near 35 mm. The wrong one leaves a ledge that traps product or narrows the flow."),
              ("Are TC, tri-clamp and tri-clover gaskets the same?", "Yes. All three names describe the gasket that sits between two flanged ferrules held by a hinged clamp. Quote the size in inches or DN and the name will not matter."),
              ("Is your TC gasket food grade or pharma grade?", DOCS_ANSWER)],
        guide="tc-gasket-size-chart"),
    dict(
        slug="silicone-bellows", name="Silicone bellows", img="white-bellows-flanged-ends",
        card="Convoluted sleeves with flanged ends, in white and colours.",
        title="Silicone Bellows Manufacturer in Vasai, near Mumbai",
        desc="Silicone bellows with flanged or plain ends, moulded in Vasai East. White and colours, to your diameter, length and number of convolutions.",
        lead="Gayatri Industries moulds silicone bellows in Vasai East: flexible, folded sleeves that move with a machine and keep product in and dust out. We supply white bellows with flanged ends in quantity, and other colours to order. Send the diameters, the free length and the end style.",
        photos=[("white-bellows-flanged-ends", "Two white bellows with flanged and lugged ends"), ("white-silicone-bellows-packed", "White silicone bellows stacked and bagged for dispatch"), ("silicone-bellows-colours", "Silicone bellows in blue, white, green, black and red-brown")],
        facts=[("Colours", "White, and others to order"), ("Ends", "Flanged, lugged or plain cuff"), ("Size", "To your diameters and length"), ("Made to", "Drawing, sample or worn part"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.bellows,
        measure=[("Inside diameter", "At the cuff or flange, where the bellow grips."), ("Outside diameter", "Across the folds. Check it clears the parts around it."), ("Free length", "Length at rest, plus the shortest and longest it must reach."), ("Convolutions", "How many folds. Count them on the old part."), ("End style", "Flange, lug or plain cuff, with hole positions if it is bolted.")],
        uses=["Pharmaceutical machinery", "Food and beverage equipment", "Laboratory instruments", "Covers on moving rods and joints"],
        limits="A bellow folds and flexes, so sharp edges and over-extension tear it first. Silicone has lower tear strength than many rubbers. Tell us the stroke and the number of cycles, and round off any metal edge the bellow touches.",
        faqs=[("Can you copy a worn silicone bellow?", "Yes. Send the old bellow even if it has torn. We measure the ends, the folds and the wall from it, confirm the free length with you, and make a sample for you to approve before production."),
              ("Which colours can you make?", "We supply white in quantity and can match other colours to your requirement. Coloured silicone needs pigment, so if the part touches product, tell us which test report you need for the finished colour."),
              ("Is your bellow food grade?", DOCS_ANSWER), ("What temperature can a silicone bellow take?", TEMP_ANSWER)],
        guide="silicone-hardness-guide"),
    dict(
        slug="silicone-caps", name="Silicone caps and stoppers", img="red-silicone-caps",
        card="Caps, plugs and covers for tubes, ports and glass vessels.",
        title="Silicone Cap and Stopper Manufacturer, Vasai near Mumbai",
        desc="Silicone caps, plugs and glass vessel covers moulded in Vasai East, Maharashtra. Send the bore and depth, or a sample. Trial lots to bulk orders.",
        lead="Gayatri Industries moulds silicone caps, plugs and vessel covers in Vasai East. Red caps close tube ends and ports, plugs fill inspection openings, and flexible covers seal the mouth of glass vessels. We make each one to the size of the opening it has to close.",
        photos=[("red-silicone-caps", "Red silicone caps"), ("clear-glass-vessel-cap", "Clear flexible cap for a glass vessel, held in the hand"), ("white-plug-and-cap", "White inspection plug beside a larger matching cap")],
        facts=[("Types", "Caps, plugs, stoppers, vessel covers"), ("Colours", "Red, white, clear, others to order"), ("Size", "To your opening"), ("Made to", "Drawing, sample or the part it fits"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.cap,
        measure=[("What it closes", "Outside diameter for a cap, inside diameter for a plug."), ("Depth", "How far the cap goes over, or the plug goes in."), ("Wall", "Thicker walls hold tighter and stretch less."), ("Grip", "Push fit, stretch fit, or held by a clamp or ring."), ("Conditions", "Autoclave, vacuum, chemical or simple dust cover.")],
        uses=["Glass vessel closures", "Laboratory ports and tube ends", "Masking and protection in hot processes", "Inspection openings on housings"],
        limits="A silicone cap keeps dust, splash and handling out. It does not hold pressure unless a clamp backs it up. Avoid strong acids, caustic solutions and fuel vapour.",
        faqs=[("Should I size a silicone cap smaller than the tube?", "Yes, for a stretch fit. Give us the exact outside diameter of the tube and tell us how tight the cap should grip. We set the interference and send a sample for you to try before production."),
              ("Can a silicone cap go in an autoclave?", "Many silicone parts do, but repeated steam ages silicone faster than dry heat. Tell us the temperature, the time and how many cycles you expect, and we will advise on the compound and wall."),
              ("Can you match a cap from a sample?", "Yes. Send one or two caps, or the part they close. We confirm material, price and lead time, then make a sample for your approval."), ("What is the smallest quantity you make?", QTY_ANSWER)],
        guide="silicone-hardness-guide"),
    dict(
        slug="silicone-cords-profiles", name="Silicone cords and profiles", img="silicone-cords-profiles",
        card="Round, square, D, P and U sections for doors, lids and panels.",
        title="Silicone Cord and Profile Manufacturer, Vasai near Mumbai",
        desc="Silicone cords and door seal profiles in round, square, D, P and U sections, in several colours. Made to your section by Gayatri Industries, Vasai East.",
        lead="Gayatri Industries supplies silicone cords and profiles in a range of colours and cross-sections. Use round and square cord in grooves and lids, and D, P or U profiles on doors, hatches and panel edges. Send a short cut piece and we can work from that.",
        photos=[("silicone-cords-profiles", "Silicone cords and profiles in several colours and cross-sections")],
        facts=[("Sections", "Round, square, D, P, U, hollow"), ("Colours", "Several, matched to requirement"), ("Supplied", "By length"), ("Made to", "Drawing or a cut sample"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.profiles,
        measure=[("Section", "A sketch with every width and height, or a 50 mm cut piece."), ("Groove or gap", "The space the seal sits in, and how far the door closes on it."), ("Length", "Total metres, or the finished length of each piece."), ("Corners", "Tell us if the seal must turn tight corners or form a closed loop."), ("Heat", "Oven and dryer doors need the peak temperature at the seal.")],
        uses=["Oven, dryer and autoclave doors", "Tank lids and hatches", "Clean equipment panels", "Gasket grooves on machine covers"],
        limits="A profile that is too hard will not close, and one that is too soft takes a set. Give us the closing gap as well as the section. Silicone tears more easily than EPDM where a door drags across it.",
        faqs=[("How much should a silicone door seal compress?", "It depends on the section. A hollow D or P profile closes much further than solid cord at the same force. Give us the gap with the door shut and the force you have available, and we will suggest a section and hardness."),
              ("Can you match an old profile?", "Yes. Send a 50 mm cut piece from a section that has not been crushed. If all of it has been crushed, send that with the size of the groove."),
              ("What temperature can silicone profile take?", TEMP_ANSWER), ("Do you sell by the metre?", "We supply by length. Send the total metres you need and we will quote, from trial lots to bulk orders.")],
        guide="silicone-vs-epdm-gaskets"),
    dict(
        slug="silicone-sheets", name="Silicone sheets", img="silicone-sheets",
        card="Sheet in several colours for cutting gaskets, pads and liners.",
        title="Silicone Rubber Sheet Manufacturer in Vasai, near Mumbai",
        desc="Silicone rubber sheets in several colours for cutting gaskets, pads and heat-resistant liners. Give thickness, size and hardness for a quote.",
        lead="Gayatri Industries supplies silicone rubber sheets in several colours, ready to cut into gaskets, pads and liners. Order plain sheet and cut it in your own workshop, or send the drawing and ask for finished gaskets. Give us the thickness, the sheet size and the hardness.",
        photos=[("silicone-sheets", "Silicone rubber sheets in pink, navy, green, cream, blue and grey")],
        facts=[("Supplied as", "Sheet, or gaskets cut from it"), ("Colours", "Several, matched to requirement"), ("Size", "To your length, width, thickness"), ("Hardness", "To your requirement"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.sheet,
        measure=[("Thickness", "The one that matters most. Give a tolerance if the joint needs it."), ("Length and width", "The largest gasket you need to cut from one sheet."), ("Hardness", "Softer for light covers, firmer for bolted flanges."), ("Finish", "Smooth or fabric texture, and colour."), ("Contact", "What the sheet touches, and the temperature.")],
        uses=["Cutting gaskets and pads", "Heat-resistant lining", "Pharmaceutical and food equipment", "Work surfaces around hot parts"],
        limits="Sheet gaskets suit flat, evenly bolted joints. For a clamp ferrule or a groove, a moulded gasket seals better than a cut one. Avoid silicone sheet around fuels and mineral oil.",
        faqs=[("Which thickness of silicone sheet should I use for a gasket?", "Use the thinnest sheet that still fills the unevenness of both faces. Stiff machined flanges need less thickness than thin pressed covers. Send the joint details and we will suggest a thickness and hardness together."),
              ("Can you cut gaskets from the sheet for me?", "Yes. Send a drawing, a DXF file or the old gasket with the quantity. We confirm material, price and lead time before any cutting starts."),
              ("Is silicone sheet food grade?", DOCS_ANSWER), ("What temperature can silicone sheet take?", TEMP_ANSWER)],
        guide="silicone-hardness-guide"),
    dict(
        slug="silicone-seal-rings", name="Silicone seal rings and O-rings", img="red-silicone-seal-ring",
        card="Moulded rings for lids, housings and glass.",
        title="Silicone O-Ring and Seal Ring Manufacturer, near Mumbai",
        desc="Silicone O-rings, lip rings and flat seal rings moulded in Vasai East, Maharashtra, to your inside diameter and section. Send a sample or drawing.",
        lead="Gayatri Industries moulds silicone O-rings, lipped seal rings and flat rings in Vasai East. They seal lids, housings, joints and glassware where heat or cleanliness rules out ordinary rubber. Give us the inside diameter and the section, or send the ring you need to replace.",
        photos=[("red-silicone-seal-ring", "Thick red-brown moulded seal ring"), ("red-silicone-seal-ring-flat", "Flat red-brown seal ring with a lip"), ("white-seal-ring", "Large thin white seal ring")],
        facts=[("Types", "O-rings, lip rings, flat rings"), ("Colours", "Red-brown, white, others to order"), ("Size", "To your inside diameter and section"), ("Made to", "Drawing, sample or groove size"), ("Quantity", "Trial lots to bulk orders")],
        drawing=d.ring,
        measure=[("Inside diameter", "Lay the ring flat without stretching it."), ("Section", "Thickness of the ring itself, measured in two places."), ("Groove", "Width and depth of the groove it sits in, if there is one."), ("Movement", "Static joint, or does something slide or turn against it?"), ("Contact", "The fluid, the temperature and the cleaning method.")],
        uses=["Tank and vessel lids", "Filter housings", "Glassware and instruments", "Food and beverage equipment"],
        limits="Use silicone rings in joints that stay still. Silicone wears and tears when a shaft slides or turns against it, so ask us about a rubber seal for moving parts.",
        faqs=[("How do I measure a silicone O-ring?", "Lay it flat and measure the inside diameter across two directions, then measure the thickness of the ring in two places. Give both numbers in millimetres. A stretched or flattened ring reads wrong, so the groove dimensions help too."),
              ("Can I use a silicone O-ring on a rotating shaft?", "We advise against it. Silicone has poor wear and tear resistance next to other rubbers. Keep it for lids, flanges and housings, and tell us the shaft speed and fluid if you need a moving seal."),
              ("Can you make large rings?", "Send the inside diameter and section and we will confirm whether we can mould the ring in one piece. For very large rings, joined cord can be the better choice."), ("What is the smallest quantity you make?", QTY_ANSWER)],
        guide="silicone-vs-epdm-gaskets"),
]

STEPS = [("Send what you have", "A drawing, a sample, a worn part or the dimensions. A clear photo with one measurement is enough to start."),
         ("We confirm the material", "Compound, hardness, colour and dimensions, checked against how you will use the part."),
         ("You get price and lead time", "Both in writing, before you commit to anything."),
         ("You approve a sample", "For custom parts we make a sample first. Production waits for your yes."),
         ("We produce and deliver", "Approved parts go into production and ship to the agreed date.")]

HOME_FAQ = [
    ("What does Gayatri Industries make in silicone?", "Gayatri Industries manufactures silicone tubing, TC gaskets, bellows, caps, cords and profiles, sheets, seal rings and O-rings at Valiv, Vasai East, Maharashtra. The company was established in 2004. Standard shapes and parts made to a customer's drawing or sample are both available."),
    ("Can you make a silicone part from a sample?", "Yes. Send the sample, or a worn part if that is all you have. We confirm material, price and lead time, make a sample for you to approve, then start production."),
    ("What is the minimum order quantity?", QTY_ANSWER),
    ("Are your silicone parts food grade or pharma grade?", DOCS_ANSWER),
    ("Is Gayatri Industries ISO 9001 certified?", "Yes. Gayatri Industries holds ISO 9001 certification for its quality management system. Ask for a copy of the certificate with your quotation. ISO 9001 covers how a company manages quality. It is not a test report for a material or a part."),
]

CONTACT_FAQ = [
    ("How do I place an order with Gayatri Industries?", "Send the part, size, quantity and delivery address by WhatsApp, email or the form on this page. We reply in writing with the material, price and lead time. The order is confirmed when you accept that quotation. Custom parts go into production after you approve a sample."),
    ("Can I send a photo or drawing on WhatsApp?", f"Yes. Message {PHONE} with a photo, a drawing or a PDF, one measurement in millimetres and the quantity. Put a ruler or caliper beside the part in the photo so we can read the scale."),
    ("What should a silicone enquiry include?", "The product, the size, the quantity, what the part touches and the working temperature. Name any certificate or test report you need. If something is missing, send what you have and we will ask for the rest."),
]

INDUSTRIES = [
    ("pharmaceutical", "Pharmaceutical", "Pharma plants buy silicone for clamp joints, transfer lines and machine covers, and replace it on a schedule. A useful enquiry names the equipment, the cleaning cycle and the documents your quality team will ask for.",
     [("tc-gaskets", "Clamp joints on process lines"), ("silicone-tubing", "Transfer and filling lines"), ("silicone-bellows", "Covers and connectors on tablet and powder machinery"), ("silicone-seal-rings", "Lids and filter housings")],
     "Tell us at the start if you need a test report, batch traceability or a platinum-cured compound. We will say in writing what we can provide before you place the order."),
    ("food-beverage", "Food and beverage", "Food lines need parts that take hot cleaning, hold their shape and come off for washing. Silicone suits hot and dry duty. For steam and hot caustic, compare EPDM.",
     [("silicone-tubing", "Dosing and transfer of liquids"), ("tc-gaskets", "Clamped pipe joints"), ("silicone-cords-profiles", "Oven, dryer and tank lid seals"), ("silicone-bellows", "Flexible connectors on filling machines")],
     "Give us the cleaning chemical, its strength and its temperature. Those three facts change the material more often than the product does."),
    ("laboratory", "Science and laboratory", "Laboratories order small lots of odd sizes, and the part often has to fit glassware nobody makes any more. Our customers include IIT Roorkee and IISc Bangalore.",
     [("silicone-tubing", "Transparent lines for liquids and gas"), ("silicone-caps", "Stoppers, port caps and glass vessel covers"), ("silicone-seal-rings", "Rings for lids and instruments"), ("silicone-sheets", "Pads and gaskets cut to shape")],
     "Send the glassware size or the part itself. We quote trial lots, so a small order is a fair question."),
]

def clamp_table():
    inch = {"½ inch": "12.7", "¾ inch": "19.05", "1 inch": "25.4", "1½ inch": "38.1", "2 inch": "50.8", "2½ inch": "63.5", "3 inch": "76.2", "4 inch": "101.6", "6 inch": "152.4", "8 inch": "203.2"}
    f = lambda v: f"{v:g}"
    a = "".join(f"<tr><th scope=row>{n.replace(" ", "&nbsp;")}</th><td>{inch[n]}</td><td>{f(od)}</td><td>{f(b)}</td></tr>" for od, c in CLAMPS for n, b in c if n in inch)
    b_ = "".join(f"<tr><th scope=row>{n}</th><td>{f(od)}</td><td>{f(b)}</td></tr>" for od, c in CLAMPS for n, b in c if n.startswith("DN"))
    return (f'<div class="tw"><table><caption>Inch tri-clamp sizes, in millimetres</caption><thead><tr><th scope=col>Size</th><th scope=col>Tube outside diameter</th><th scope=col>Flange width</th><th scope=col>Tube bore</th></tr></thead><tbody>{a}</tbody></table></div>',
            f'<div class="tw"><table><caption>DIN 32676 series A sizes, in millimetres</caption><thead><tr><th scope=col>Size</th><th scope=col>Flange width</th><th scope=col>Bore</th></tr></thead><tbody>{b_}</tbody></table></div>')

_inch, _din = clamp_table()

DENSITY = 1.15  # g/cm3, middle of the range Wacker lists for extrusion grades
TUBES = [(2, 1), (3, 1), (4, 1), (5, 1.5), (6, 1), (6, 2), (8, 1), (8, 2), (10, 2), (10, 3), (12, 2), (12, 3), (16, 3), (20, 3), (25, 3), (25, 5)]


def tube_facts(bore, wall):
    """Outside diameter in mm, then grams per metre, metres per kilogram and millilitres per metre."""
    od = bore + 2 * wall
    grams = pi / 4 * (od ** 2 - bore ** 2) * DENSITY  # 1 mm2 over 1 m is 1 cm3
    return od, grams, 1000 / grams, pi / 4 * bore ** 2


def tube_table():
    row = lambda b, w: "<tr><th scope=row>{:g}&nbsp;×&nbsp;{:g}</th><td>{:g}</td><td>{:.0f}</td><td>{:.1f}</td><td>{:.0f}</td></tr>".format(b, w, *tube_facts(b, w))
    return f'<div class="tw"><table><caption>Silicone tubing sizes in millimetres, with calculated weight and volume</caption><thead><tr><th scope=col>Bore × wall</th><th scope=col>Outside diameter</th><th scope=col>Grams per metre</th><th scope=col>Metres per kg</th><th scope=col>Holds, ml per metre</th></tr></thead><tbody>{"".join(row(*t) for t in TUBES)}</tbody></table></div>'

MATERIAL_TABLE = """<div class="tw"><table><caption>Silicone, EPDM and PTFE for clean process joints</caption>
<thead><tr><th scope=col>What matters</th><th scope=col>Silicone</th><th scope=col>EPDM</th><th scope=col>PTFE</th></tr></thead><tbody>
<tr><th scope=row>Working temperature, standard compound</th><td>-60 to 205 °C</td><td>-55 to 150 °C</td><td>Up to 260 °C</td></tr>
<tr><th scope=row>Repeated steam</th><td>Weak point</td><td>Good, below 150 °C</td><td>Good</td></tr>
<tr><th scope=row>Dry heat</th><td>Very good</td><td>Fair</td><td>Very good</td></tr>
<tr><th scope=row>Acids and caustic cleaners</th><td>Weak point</td><td>Good with many</td><td>Resists nearly all</td></tr>
<tr><th scope=row>Vegetable and animal oils</th><td>Good</td><td>Check first</td><td>Good</td></tr>
<tr><th scope=row>Mineral oil and fuel</th><td>Avoid</td><td>Avoid</td><td>Good</td></tr>
<tr><th scope=row>Springs back after clamping</th><td>Very good</td><td>Good</td><td>Poor, it creeps</td></tr>
</tbody></table></div>"""
for _cls, _words in dict(yes="Very good|Good|Resists nearly all", some="Fair|Check first", no="Weak point|Avoid|Poor").items():
    MATERIAL_TABLE = re.sub(f"<td>(?=(?:{_words})\\b)", f'<td class="{_cls}">', MATERIAL_TABLE)

GUIDES = [
    dict(slug="tc-gasket-size-chart", h1="TC gasket size chart in mm, inch and DN", finder=True,
         title="TC Gasket Size Chart in mm, Inch and DN",
         desc="TC gasket size chart with flange width and bore in mm for ½ to 8 inch and DN 10 to DN 100 tri-clamp fittings, and how to measure yours correctly.",
         card="Flange width and bore for ½ to 8 inch and DN 10 to DN 100.",
         lead="Tri-clamp gaskets are sized by the tube, not by the flange you can see. Measure the flat face of the ferrule in millimetres and match it here: 25 mm is ½ or ¾ inch, 50.5 mm is 1 or 1½ inch, 64 mm is 2 inch, 91 mm is 3 inch and 119 mm is 4 inch.",
         body=f"""<h2 id="chart">Which size is my tri-clamp fitting?</h2>
<p>The name on a tri-clamp fitting is the outside diameter of the tube welded to it. The flange is wider. That is why a 2 inch fitting measures 64 mm across the face and not 50.8 mm. Buyers who order by the flange width end up one size too large.</p>
{_inch}
<p>The bore column is for the common inch tube wall. Heavier or lighter tube changes it, so measure the bore as well.</p>
<h2>What are the DN sizes?</h2>
<p>European equipment often follows DIN 32676. Some flanges match the inch series and some do not. DN 80 has a 106 mm flange, which matches none of the inch sizes above.</p>
{_din}
<p>DIN 32676 has other series for other tube standards. If your drawing names a series, send us that page.</p>
<h2>How do I measure a TC gasket?</h2>
<ol><li>Open the clamp and wipe both ferrule faces clean.</li><li>Measure straight across the flat face, outer edge to outer edge, in millimetres.</li><li>Measure the bore of the pipe.</li><li>Match the flange first, then use the bore to choose between sizes that share it.</li><li>Measure an unused gasket for thickness if you have one. A used gasket is already squashed.</li></ol>
<h2>What happens with the wrong size?</h2>
<p>A bore that is too large leaves a pocket where product collects and cleaning cannot reach. A bore that is too small stands in the flow and the edge wears away into the product. On 1 inch and 1½ inch fittings both mistakes are easy, because the clamp closes on either gasket.</p>""",
         faqs=[("What size is a TC gasket with a 50.5 mm flange?", "It fits a 1 inch or 1½ inch tri-clamp, or DN 25, DN 32 or DN 40 in the DIN 32676 series. Measure the bore to decide: about 22 mm is 1 inch and about 35 mm is 1½ inch."),
               ("What is the flange size of a 2 inch tri-clamp?", "A 2 inch tri-clamp ferrule measures 64 mm across the face. The tube is 50.8 mm outside and the bore is about 47.5 mm."),
               ("Are inch and DN gaskets interchangeable?", "Only where both the flange and the bore match. A 2 inch and a DN 50 ferrule share a 64 mm flange, but the bores are 47.5 mm and 50 mm, so the gasket edge will not sit flush.")],
         src=["usalab", "eagle", "din", "din2"], product="tc-gaskets"),
    dict(slug="silicone-vs-epdm-gaskets", h1="Silicone or EPDM: choosing a gasket for clean process lines", finder=False,
         title="Silicone vs EPDM vs PTFE Gaskets Compared",
         desc="Silicone, EPDM and PTFE gaskets compared for steam, dry heat, CIP chemicals and oils, with temperature limits and a simple way to choose.",
         card="Steam, dry heat, cleaning chemicals and oils, side by side.",
         lead="Choose silicone for dry heat, wide temperature swings and frequent opening. Choose EPDM for repeated steam and hot caustic cleaning. Choose PTFE for aggressive chemicals, and accept that you will need to tighten the clamp again as it creeps.",
         body=f"""<h2>How do silicone, EPDM and PTFE compare?</h2>
{MATERIAL_TABLE}
<p>Temperatures for silicone and EPDM are Marco Rubber's figures for its standard compounds. Compounds differ between makers. Use the table to shortlist, then confirm the limit for the compound you are buying.</p>
<h2>When should I choose silicone?</h2>
<p>Pick silicone when the joint sees dry heat, freezing or both, when operators open it often, and when the product is water-based or a food oil. It stays soft in the cold and recovers well after clamping. It tears more easily than EPDM, so sharp ferrule edges shorten its life.</p>
<h2>When should I choose EPDM?</h2>
<p>Pick EPDM when the line gets steamed or runs hot caustic. Marco Rubber lists steam below 300 °F (about 150 °C), acids and bases among its strengths. Keep EPDM away from mineral oil and petroleum, which swell it.</p>
<h2>When should I choose PTFE?</h2>
<p>Pick PTFE when the chemical would attack both rubbers. PTFE does not spring back like rubber. It flows slowly under the clamp, called creep or cold flow, so joints can loosen and need tightening again.</p>
<h2>What should I tell the supplier?</h2>
<p>Give the product in the line, the cleaning chemical with its strength, the highest temperature, whether that heat is dry or steam, and how often the joint is opened. We make gaskets in silicone and in rubber, so you can ask us to quote both.</p>""",
         faqs=[("Is silicone or EPDM better for steam?", "EPDM. Marco Rubber lists steam as a limitation of silicone and a strength of EPDM below about 150 °C. Silicone can survive steam cycles, but it ages faster and needs replacing sooner."),
               ("Which gasket is best for hot oil?", "For vegetable or animal oil, silicone performs well. For mineral oil or fuel, avoid both silicone and EPDM and ask for an oil-resistant rubber."),
               ("Can I replace a PTFE gasket with silicone?", "Yes, if the chemical and temperature allow it. Silicone seals at lower clamp force and springs back. Check the cleaning chemical first, because silicone resists strong acid and caustic far less than PTFE.")],
         src=["marco", "ptfe"], product="tc-gaskets"),
    dict(slug="silicone-tubing-guide", h1="How to choose and measure silicone tubing", finder=False,
         title="Silicone Tubing Guide: Size, Wall and Cure",
         desc="How to measure silicone tubing, choose a wall thickness, and decide between platinum-cured and peroxide-cured tube for food, lab and pharma use.",
         card="Bore, wall, hardness, and platinum or peroxide cure.",
         lead="Order silicone tubing by bore, wall and length, in that order. The bore must match your fitting, the wall must stop the tube from kinking or collapsing, and the cure system matters when the fluid is a drug, a food or a sensitive sample.",
         body="""<h2>How do I measure silicone tubing?</h2>
<p>Cut the end square. Measure the bore and the outside diameter in millimetres. Subtract the bore from the outside diameter and divide by two to get the wall. A tube with a 10 mm bore and a 16 mm outside diameter has a 3 mm wall. Soft tube squashes under a caliper, so close the jaws until they touch and stop there. The <a href="silicone-tubing-size-chart.html">silicone tubing size chart</a> lists common sizes with weight and volume per metre.</p>
<h2>Which wall thickness do I need?</h2>
<ul><li><strong>Gravity flow and short lines:</strong> a thin wall is easy to route and fit.</li><li><strong>Tight bends:</strong> a thicker wall resists kinking.</li><li><strong>Vacuum:</strong> a thick wall and firmer compound stop the tube from collapsing.</li><li><strong>Peristaltic pumps:</strong> the pump maker sets the bore and wall. Follow that size exactly.</li><li><strong>Pressure:</strong> plain tube has no reinforcement. Give us the pressure and let us tell you if it suits.</li></ul>
<h2>What is the difference between platinum-cured and peroxide-cured tubing?</h2>
<p>Both start as the same kind of silicone. The cure system is what turns it into rubber.</p>
<div class="tw"><table><caption>Platinum and peroxide cure compared</caption><thead><tr><th scope=col>Point</th><th scope=col>Platinum-cured</th><th scope=col>Peroxide-cured</th></tr></thead><tbody>
<tr><th scope=row>By-products</th><td>No peroxide by-products</td><td>Can leave residues if not fully post-cured</td></tr>
<tr><th scope=row>Blooming</th><td>Not from peroxide</td><td>White powder can appear on the surface</td></tr>
<tr><th scope=row>Strength</th><td>Often lower tensile and tear strength</td><td>Often stronger and longer lasting in pumps</td></tr>
<tr><th scope=row>Typical choice for</th><td>Pharmaceutical and biotech fluids</td><td>General transfer and industrial lines</td></tr></tbody></table></div>
<p>Platinum cure does not settle the question alone. A 2008 Manufacturing Chemist article reported that post-cured platinum tubing gave lower extractables than tubing that had not been post-cured. If extractables matter to your process, ask for the report on the exact tube.</p>
<h2>What should I put in a tubing enquiry?</h2>
<p>Bore, wall, length and quantity. Then the fluid, the temperature, the pressure or vacuum, and whether you need platinum cure or a test report. We confirm in writing which of those we can supply for your size.</p>""",
         faqs=[("What is the white powder inside silicone tubing?", "It is usually bloom, a residue that peroxide curing can leave on the surface when tubing has not been fully post-cured. Do not use the tube on a sensitive fluid until the supplier explains it."),
               ("Can silicone tubing carry pressure?", "Only a little. Plain silicone tube has no reinforcement and swells under pressure. Higher pressures need a braided silicone hose. Send us the working pressure and temperature before you order."),
               ("Is transparent silicone tubing better than white?", "Neither is stronger because of its colour. Transparent tubing lets you see flow, bubbles and residue. White suits lines where appearance or an existing standard calls for it.")],
         src=["cure", "ilc", "marco"], product="silicone-tubing"),
    dict(slug="silicone-tubing-size-chart", h1="Silicone tubing size chart: bore, wall, weight and volume", finder=False,
         title="Silicone Tubing Size Chart: Bore, Wall, Weight per Metre",
         desc="Silicone tubing size chart in mm: bore, wall and outside diameter, with weight per metre, metres per kilogram and volume, and how to compare prices.",
         card="Outside diameter, weight per metre and volume for 16 sizes.",
         lead="Silicone tubing is named by its bore and wall. Add the wall twice to the bore to get the outside diameter: 8 mm bore with a 2 mm wall is 12 mm outside. That tube weighs about 72 grams per metre and holds about 50 ml per metre.",
         body=f"""<h2>What are the sizes, weights and volumes?</h2>
{tube_table()}
<p>We calculated the weights at a density of 1.15 g/cm³. Wacker lists its tube extrusion grades at about 1.1 to 1.2, so expect a real tube to be within about 5% before size tolerance. These are common metric combinations, not a stock list. We make to the bore, wall and length you send.</p>
<h2>How do I calculate the weight of silicone tubing?</h2>
<ol><li>Square the outside diameter in millimetres and square the bore.</li><li>Subtract the second number from the first.</li><li>Multiply by 0.785 to get the cross-section in square millimetres.</li><li>Multiply by the density, 1.15, to get grams per metre.</li></ol>
<p>For 10 mm bore and 3 mm wall, the outside diameter is 16 mm. 256 minus 100 is 156. Multiply by 0.785 and by 1.15 and you get about 141 grams per metre.</p>
<h2>How do I compare prices per metre?</h2>
<p>Compare the weight first. A 10 mm bore tube with a 3 mm wall uses about 60% more silicone than the same bore with a 2 mm wall, so the two should not cost the same. Divide each price per metre by the weight per metre and you compare like with like.</p>
<p>Then check what else differs: platinum or peroxide cure, colour, hardness, the quantity in the order, and whether a test report is included. A low price for a tube without the report your auditor needs is not the cheaper tube.</p>
<h2>How much liquid stays in the tube?</h2>
<p>The last column shows how much one metre holds. Three metres of 6 mm bore tube holds about 85 ml. Use it to plan a flush, a dose or the first draw from a pump. The wall does not change it, only the bore does.</p>""",
         faqs=[("How much does silicone tubing weigh per metre?", "It depends on the bore and wall. At a density of 1.15 g/cm³, a tube with an 8 mm bore and 2 mm wall weighs about 72 grams per metre, and a tube with a 10 mm bore and 3 mm wall weighs about 141 grams per metre."),
               ("How many metres of silicone tubing are in one kilogram?", "Divide 1,000 by the weight of one metre in grams. An 8 mm bore tube with a 2 mm wall weighs about 72 grams per metre, so one kilogram is about 14 metres."),
               ("What is the price of silicone tubing per metre in India?", "It depends on the size first, because a wider or thicker tube uses more silicone. Cure system, colour, quantity and test reports change it too. We quote each enquiry in writing. Send the bore, the wall, the total metres and the use."),
               ("How much liquid does silicone tubing hold?", "Square the bore in millimetres and multiply by 0.785 to get millilitres per metre. A 6 mm bore holds about 28 ml per metre and a 10 mm bore holds about 79 ml per metre.")],
         src=["wacker"], product="silicone-tubing"),
    dict(slug="silicone-hardness-guide", h1="Silicone hardness explained: choosing a Shore A value", finder=False,
         title="Silicone Hardness Guide, Shore A Chart",
         desc="What Shore A hardness means for silicone gaskets, tubing and caps, with everyday comparisons and a starting value for common parts.",
         card="What Shore A means, with everyday comparisons.",
         lead="Shore A is a 0 to 100 scale for how hard rubber feels. A rubber band is about 20, a pencil eraser about 55 and a shoe sole about 70. Softer silicone seals with less force. Harder silicone holds its shape under a clamp.",
         body="""<h2>What does a Shore A number feel like?</h2>
<div class="tw"><table><caption>Everyday objects on the Shore A scale, approximate</caption><thead><tr><th scope=col>Object</th><th scope=col>Shore A</th></tr></thead><tbody>
<tr><th scope=row>Rubber band</th><td>20</td></tr><tr><th scope=row>Pencil eraser</th><td>55</td></tr><tr><th scope=row>Car tyre</th><td>65 to 70</td></tr><tr><th scope=row>Shoe sole</th><td>70</td></tr><tr><th scope=row>Shopping trolley wheel</th><td>90</td></tr></tbody></table></div>
<h2>Which hardness should I ask for?</h2>
<p>Start from how the part works. These are starting points for a conversation, and we confirm the value with a sample.</p>
<ul><li><strong>Stretch caps and light covers:</strong> go softer, so the part stretches over and grips.</li><li><strong>Bellows:</strong> soft to medium, so the folds move without cracking.</li><li><strong>Clamp gaskets and flat gaskets:</strong> medium to firm, so the clamp does not squeeze the gasket into the bore.</li><li><strong>Vacuum tubing:</strong> firmer, so the tube stays open.</li></ul>
<h2>How do I check the hardness of an old part?</h2>
<p>A Shore A durometer pressed on a flat area gives the reading. Thin parts read wrong because the gauge feels the table underneath, so stack pieces or use a thicker spot. Heat and chemicals change rubber over time, which means a worn part may no longer have the hardness it started with. If you cannot measure it, send us the part.</p>
<h2>Does harder mean better?</h2>
<p>No. A gasket that is too hard needs more clamp force and can leak at low bolt load. One that is too soft squeezes out of the joint. If a gasket keeps failing, tell us how it fails and we can move the hardness in the right direction.</p>""",
         faqs=[("What Shore A hardness is best for a silicone gasket?", "Medium to firm grades suit most clamped and bolted joints, and softer grades suit light covers with little closing force. The joint decides, so send the flange, the clamp or bolt details and the old gasket if you have it."),
               ("Is hardness the same as strength?", "No. Shore A measures how far a pin sinks into the surface. Tensile and tear strength are separate tests. Two silicones with the same hardness can tear at different loads.")],
         src=["shore", "shore2"], product="custom-silicone-parts"),
    dict(slug="food-pharma-silicone-documents", h1="Food grade and pharma grade silicone: which documents to ask for", finder=False,
         title="Food and Pharma Grade Silicone Documents",
         desc="What ISO 9001, 21 CFR 177.2600 and USP Class VI each prove about a silicone part, what they do not prove, and what to ask before you order.",
         card="What ISO 9001, 21 CFR 177.2600 and USP Class VI each prove.",
         lead="No single certificate makes silicone food grade or pharma grade. ISO 9001 covers the company's quality system. 21 CFR 177.2600 sets extraction limits for rubber in repeated food contact. USP Class VI tests biological reactivity. Ask for the one your process needs, on the compound you are buying.",
         body="""<h2>What does each document prove?</h2>
<div class="tw"><table><caption>Common documents for silicone parts</caption><thead><tr><th scope=col>Document</th><th scope=col>What it covers</th><th scope=col>What it does not cover</th></tr></thead><tbody>
<tr><th scope=row>ISO 9001 certificate</th><td>How the company manages quality</td><td>Whether a compound suits food or drug contact</td></tr>
<tr><th scope=row>21 CFR 177.2600</th><td>Permitted ingredients and extraction limits for rubber used repeatedly with food in the USA</td><td>Drug contact, or baby bottle teats, which it excludes</td></tr>
<tr><th scope=row>USP Class VI</th><td>Biological reactivity tests on the material</td><td>Food contact approval, or safety of the finished system</td></tr>
<tr><th scope=row>Material test certificate</th><td>Hardness and other properties of a batch</td><td>Food or drug contact on its own</td></tr></tbody></table></div>
<h2>What are the limits in 21 CFR 177.2600?</h2>
<p>The US rule tests the finished rubber article and limits what comes out of it.</p>
<ul><li><strong>Watery foods:</strong> up to 20 milligrams per square inch in the first 7 hours of extraction in boiling distilled water, then up to 1 milligram in the next 2 hours.</li><li><strong>Fatty foods:</strong> up to 175 milligrams per square inch in the first 7 hours in n-hexane, then up to 4 milligrams in the next 2 hours.</li></ul>
<p>The rule also asks you to clean the article thoroughly before its first contact with food.</p>
<h2>What can Gayatri Industries provide?</h2>
<p>We hold ISO 9001 certification for our quality management system and can send the certificate with your quotation. We do not claim food or pharma compliance for every silicone part, because compliance belongs to a compound and its report. Name the document you need in your enquiry, and we will tell you in writing whether we can supply it for that part.</p>
<h2>What should I ask any supplier?</h2>
<ol><li>Which compound will you use for my part?</li><li>Is the report for that compound, in that colour?</li><li>Who did the test, and on what date?</li><li>Will the certificate name my batch?</li><li>Will you tell me before you change the compound?</li></ol>""",
         faqs=[("Does ISO 9001 mean a silicone part is food grade?", "No. ISO 9001 certifies the company's quality management system. Food contact depends on the compound and a test report for it, such as one against 21 CFR 177.2600."),
               ("Is USP Class VI the same as food grade?", "No. USP Class VI reports biological reactivity tests on a material. Food contact falls under separate rules, so a food line and a drug line can need different documents."),
               ("Is 21 CFR 177.2600 an Indian rule?", "No. It is a United States regulation. Many Indian buyers ask for it because their customers or auditors do. Check what your own market and auditor require.")],
         src=["fda", "usp", "iso"], product="custom-silicone-parts"),
]
