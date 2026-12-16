"""📜 History: how people learned to count cleverly, from ancient India to modern computers."""
import streamlit as st

from core.settings import SERIES
from core.ui import heading, md

# (year label, sort key, era, title, who, text, where to try it in the app)
EVENTS = [
    ("c. 800 BCE", -800, "Ancient", "The 64 hexagrams", "I Ching, China",
     "The Book of Changes builds 64 symbols from six lines, each solid or broken: 2⁶ patterns, written out long before anyone called it combinatorics.",
     "Counter › Arrange, repeats ok"),
    ("c. 600 BCE", -600, "Ancient", "63 flavours", "Suśruta Saṃhitā, India",
     "The Indian medical text lists 63 combinations that can be made from 6 basic tastes, which is every non-empty group: 2⁶ − 1. Its exact date is debated.",
     "Pascal › Row sums"),
    ("c. 200 BCE", -200, "Ancient", "Poetry in binary", "Piṅgala, India",
     "Studying Sanskrit metres made of short and long syllables, Piṅgala counted the patterns of each length. His rules hint at binary numbers and Pascal's triangle.",
     "Visualiser › Counting tree"),
    ("c. 850", 850, "Medieval", "The first nCr formula", "Mahāvīra, India",
     "In Gaṇita-sāra-saṅgraha, Mahāvīra gave the general rule for the number of ways to choose r things from n, the formula we still use.",
     "Counter › Choose"),
    ("c. 975", 975, "Medieval", "Mount Meru", "Halāyudha, India",
     "Explaining Piṅgala, Halāyudha described the Meru-prastāra, a 'staircase of Mount Meru' that is Pascal's triangle by another name.",
     "Pascal › Numbers"),
    ("c. 1000", 1000, "Medieval", "The triangle in Persia", "al-Karajī & Omar Khayyām",
     "Persian mathematicians used the triangle of coefficients to expand (a + b)ⁿ. In Iran it's still called Khayyām's triangle.",
     "Pascal › Binomial theorem"),
    ("1150", 1150, "Medieval", "Līlāvatī's puzzles", "Bhāskara II, India",
     "Bhāskara's Līlāvatī asks how many numbers can be made by rearranging given digits, and gives rules for repeated digits too.",
     "Words"),
    ("1261", 1261, "Medieval", "Yang Hui's triangle", "Yang Hui, China",
     "Yang Hui printed the triangle, crediting Jia Xian from about 200 years before. In China it's known as Yang Hui's triangle.",
     "Pascal › Numbers"),
    ("1303", 1303, "Medieval", "The Jade Mirror", "Zhu Shijie, China",
     "Zhu Shijie's Jade Mirror of the Four Unknowns opens with a beautiful drawing of the triangle up to row 8.",
     "Pascal › Odd & even"),
    ("1321", 1321, "Medieval", "Proofs by induction", "Levi ben Gershon, France",
     "Gersonides proved the formulas for permutations and combinations, using an early form of proof by induction.",
     "Learn"),
    ("1654", 1654, "Early modern", "Pascal & Fermat", "Blaise Pascal, Pierre de Fermat",
     "Their letters about splitting the stakes of an unfinished game began probability theory. Pascal's Treatise on the Arithmetical Triangle followed.",
     "Pascal"),
    ("1665", 1665, "Early modern", "Any power at all", "Isaac Newton",
     "Newton extended the binomial theorem to fractional and negative powers, turning (1 + x)ⁿ into an endless series.",
     "Pascal › Binomial theorem"),
    ("1666", 1666, "Early modern", "The art of combining", "Gottfried Leibniz",
     "As a young student, Leibniz wrote Dissertatio de arte combinatoria, dreaming that all reasoning could be done by combining basic ideas.",
     None),
    ("1708", 1708, "Early modern", "The matching problem", "Pierre Rémond de Montmort",
     "Montmort asked: shuffle cards numbered 1 to n; what's the chance none is in its own place? The answer approaches 1/e.",
     "Visualiser › Secret Santa"),
    ("1713", 1713, "Early modern", "Ars Conjectandi", "Jacob Bernoulli",
     "Published after his death, Bernoulli's book set out permutations and combinations carefully and linked them to probability.",
     "Counter"),
    ("1736", 1736, "Early modern", "The bridges of Königsberg", "Leonhard Euler",
     "Euler proved you can't cross all seven bridges once each. It was the birth of graph theory.",
     None),
    ("1751", 1751, "Early modern", "Cutting polygons", "Leonhard Euler",
     "Euler counted the ways to cut a polygon into triangles with its diagonals: 1, 2, 5, 14, 42… the numbers now named after Catalan.",
     "Visualiser › Catalan"),
    ("1782", 1782, "Early modern", "The 36 officers", "Leonhard Euler",
     "Can 36 officers of 6 ranks and 6 regiments stand in a square so no row or column repeats a rank or regiment? Euler suspected not. It was proved impossible in 1901.",
     None),
    ("1838", 1838, "19th century", "Brackets", "Eugène Catalan",
     "Catalan counted the ways to bracket a product, which gives the same numbers Euler found. They now carry his name.",
     "Visualiser › Catalan"),
    ("1850", 1850, "19th century", "Schoolgirls on a walk", "Thomas Kirkman",
     "15 schoolgirls walk in rows of 3 for 7 days. Can every pair walk together exactly once? Kirkman's puzzle started design theory.",
     None),
    ("1852", 1852, "19th century", "Four colours", "Francis Guthrie",
     "Do four colours always suffice to colour a map so neighbours differ? The question stayed open for 124 years.",
     None),
    ("1918", 1918, "20th century", "Counting partitions", "G. H. Hardy & S. Ramanujan",
     "Hardy and Ramanujan found an astonishing formula for p(n), the number of ways to write n as a sum of whole numbers.",
     "Counter › Sharing out"),
    ("1930", 1930, "20th century", "Complete disorder is impossible", "Frank Ramsey",
     "Ramsey showed that in any big enough group, some order must appear. Among any 6 people, 3 all know each other or 3 are all strangers.",
     None),
    ("1935", 1935, "20th century", "The happy ending problem", "Paul Erdős & George Szekeres",
     "How many points guarantee a convex polygon? The puzzle got its name because it led to Szekeres marrying Esther Klein, who first asked it.",
     None),
    ("1976", 1976, "20th century", "Four colours, by computer", "Kenneth Appel & Wolfgang Haken",
     "The four-colour theorem became the first major theorem proved with heavy computer help, checking almost 2,000 cases.",
     None),
    ("1992", 1992, "20th century", "Seven shuffles", "Dave Bayer & Persi Diaconis",
     "They showed that about 7 riffle shuffles are needed to mix a 52-card deck properly.",
     None),
    ("2005", 2005, "21st century", "Counting Sudoku", "Bertram Felgenhauer & Frazer Jarvis",
     "They counted every completed Sudoku grid: 6,670,903,752,021,072,936,960.",
     None),
    ("2010", 2010, "21st century", "God's number is 20", "Rokicki, Kociemba, Davidson & Dethridge",
     "Using Google's computers, they proved every Rubik's Cube position can be solved in 20 moves or fewer.",
     None),
    ("2016", 2016, "21st century", "The 200-terabyte proof", "Heule, Kullmann & Marek",
     "A computer settled the Boolean Pythagorean triples problem. The proof filled 200 TB, then the largest ever.",
     None),
    ("2023", 2023, "21st century", "A Ramsey breakthrough", "Campos, Griffiths, Morris & Sahasrabudhe",
     "They made the first exponential improvement in decades to the upper bound for diagonal Ramsey numbers.",
     None),
]

ERAS = ["All", "Ancient", "Medieval", "Early modern", "19th century", "20th century", "21st century"]


@st.fragment
def history_tab():
    heading("History", f"{len(EVENTS)} moments, from ancient India and China to proofs too big for a human to read.")
    era = st.segmented_control("Era", ERAS, default="All", key="hi_era", label_visibility="collapsed") or "All"
    events = [e for e in EVENTS if era == "All" or e[2] == era]
    items = []
    for i, (year, _, _, title, who, text, tryit) in enumerate(events):
        tag = f'<div class="tl-tag">Try it in {tryit}</div>' if tryit else ""
        items.append(f'<div class="tl-item" style="--c:{SERIES[i % 4]}"><div class="dot"></div><div class="tl-card"><div class="tl-year">{year}</div>'
                     f'<div class="tl-title">{title}</div><div class="tl-who">{who}</div>'
                     f'<div class="tl-text">{text}</div>{tag}</div></div>')
    md('<div class="tl">' + "".join(items) + "</div>")
