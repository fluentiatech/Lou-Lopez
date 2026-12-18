"""Build the Spanish and French pages: python scripts/idiomas.py

index.html (English) is the only source. This script writes es/index.html and fr/index.html
from it, replacing every visible text with its translation below. Run it again after any change
to index.html, including after scripts/galeria.py.

If a text in index.html changes and its translation here is not updated, the script stops and
says which one, so a page never ships half in English.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://fluentiatech.github.io/Lou-Lopez/"
LANGS = ("en", "es", "fr")

# ── Language switcher (header and mobile menu). Also used to keep index.html up to date. ──
LANG_LABEL = {"en": "English", "es": "Español", "fr": "Français"}
HREF = {  # from page (key) to language
    "en": {"en": "./", "es": "es/", "fr": "fr/"},
    "es": {"en": "../", "es": "./", "fr": "../fr/"},
    "fr": {"en": "../", "es": "../es/", "fr": "./"},
}
SWITCH_ARIA = {"en": "Language", "es": "Idioma", "fr": "Langue"}


def switcher(page):
    links = []
    for lang in LANGS:
        cur = ' aria-current="true"' if lang == page else ""
        links.append(
            f'<a href="{HREF[page][lang]}" hreflang="{lang}" lang="{lang}" title="{LANG_LABEL[lang]}"{cur}>{lang.upper()}</a>'
        )
    return f'<nav class="lang" aria-label="{SWITCH_ARIA[page]}">' + "".join(links) + "</nav>"


def alternates():
    out = [f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}" />' for l in LANGS]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}" />')
    return "\n    ".join(out)


# ── Big statements: words, with "|" where the bold part starts ──
STATEMENTS = [  # in page order: About, Career, Gallery, Highlights, Contact
    {"es": "México y Francia son mi casa. | El baloncesto es como encontré mi sitio.",
     "fr": "Le Mexique et la France sont chez moi. | Le basket, c’est là que j’ai trouvé ma place."},
    {"es": "El camino hasta hoy, | parada a parada.",
     "fr": "La route jusqu’ici, | étape par étape."},
    {"es": "El juego, | fotograma a fotograma.",
     "fr": "Le jeu, | image par image."},
    {"es": "Unas cuantas jugadas, | en bucle.",
     "fr": "Quelques actions, | en boucle."},
    {"es": "Ponte en | contacto.",
     "fr": "Prenons | contact."},
]


def statement(text):
    plain, bold = (p.split() for p in text.split("|"))
    i = 0
    parts = []
    for w in plain:
        parts.append(f'<span style="--i: {i}">{w}</span>')
        i += 1
    strong = []
    for w in bold:
        strong.append(f'<span style="--i: {i}">{w}</span>')
        i += 1
    return (
        '<h2 class="statement">\n              ' + " ".join(parts)
        + "\n              <strong>" + " ".join(strong) + "</strong>\n            </h2>"
    )


# ── Chapter paragraphs (About), keyed by their English heading ──
CHAPTERS = {
    "Two homes": {
        "es": ("Dos hogares",
               "Nací en Guadalajara, de padre mexicano y madre francesa. Cuando tenía cinco años, mi madre y yo nos "
               "mudamos a Grenoble, y cada año volvía a México a ver a mi padre. Crecer con dos familias y dos culturas "
               "me hizo quien soy, y también mi forma de jugar."),
        "fr": ("Deux maisons",
               "Je suis née à Guadalajara, d’un père mexicain et d’une mère française. À cinq ans, ma mère et moi avons "
               "déménagé à Grenoble, et chaque année je retournais au Mexique voir mon père. Grandir avec deux familles "
               "et deux cultures a fait de moi qui je suis, et a façonné ma manière de jouer."),
    },
    "The court": {
        "es": ("La pista",
               "Era una niña tímida en un país nuevo. A los ocho años probé el baloncesto en el colegio. Era nuevo para "
               "toda la clase, así que por una vez no era yo la de fuera. En la pista me sentía una más."),
        "fr": ("Le terrain",
               "J’étais une enfant timide dans un nouveau pays. À huit ans, j’ai essayé le basket à l’école. C’était "
               "nouveau pour toute la classe, alors pour une fois, je n’étais pas l’étrangère. Sur le terrain, je me "
               "sentais à égalité."),
    },
    "The long way": {
        "es": ("El camino largo",
               "Casi nada salió según lo previsto. El año en Irlanda nunca estuvo en los planes, pero me enseñó inglés y "
               "me preparó para más. Desde allí, mi padrastro y yo escribimos a cientos de universidades americanas, y "
               "unas pocas contestaron. Seguí mi instinto hasta Fairfield, donde me quedé cuatro años. En mi último año "
               "ganamos la conferencia por primera vez en 20 años. Mi único y último año en UConn fue increíble. La "
               "noche del draft fue una experiencia única que nunca olvidaré. Oyes tu nombre y piensas: ¿cómo llegué "
               "hasta aquí?"),
        "fr": ("Le long chemin",
               "Presque rien ne s’est passé comme prévu. L’année en Irlande n’a jamais été l’idée de départ, mais elle "
               "m’a appris l’anglais et m’a préparée pour la suite. De là, mon beau-père et moi avons écrit à des "
               "centaines d’universités américaines, et une poignée ont répondu. J’ai suivi mon instinct jusqu’à "
               "Fairfield, où je suis restée quatre ans. Lors de ma dernière année, nous avons remporté la conférence "
               "pour la première fois en 20 ans. Ma seule et dernière année à UConn a été incroyable. La soirée de la "
               "draft a été une expérience unique que je n’oublierai jamais. Tu entends ton nom et tu te dis : comment "
               "suis-je arrivée ici ?"),
    },
    "Now": {
        "es": ("Ahora",
               "Hoy juego en España con el Hozono Global Jairis. Después de tantas mudanzas, aquí he encontrado "
               "estabilidad y un club que se siente como una familia. Por el camino ha habido lesiones y recuperaciones "
               "largas, pero los objetivos siguen siendo los mismos. ¿Qué viene ahora?"),
        "fr": ("Maintenant",
               "Aujourd’hui, je joue en Espagne pour Hozono Global Jairis. Après avoir beaucoup bougé, j’ai trouvé ici "
               "de la stabilité, et un club qui est comme une famille. Il y a eu des blessures et de longues "
               "rééducations en chemin, mais les objectifs restent les mêmes. Et maintenant, quelle est la suite ?"),
    },
}

# ── Every other text: (English, Spanish, French). Longest first is applied automatically. ──
T = [
    # head
    ("<title>Lou López Sénéchal — Basketball player</title>",
     "<title>Lou López Sénéchal — Jugadora de baloncesto</title>",
     "<title>Lou López Sénéchal — Joueuse de basket</title>"),
    ('content="Official website of Lou López Sénéchal, professional basketball player. Same passion. Bigger dreams."',
     'content="Web oficial de Lou López Sénéchal, jugadora profesional de baloncesto. Misma pasión. Sueños más grandes."',
     'content="Site officiel de Lou López Sénéchal, joueuse de basket professionnelle. Même passion. Des rêves plus grands."'),

    # header, menus, footer
    ('aria-label="Lou López Sénéchal, home"', 'aria-label="Lou López Sénéchal, inicio"', 'aria-label="Lou López Sénéchal, accueil"'),
    ('aria-label="Lou López Sénéchal, back to top"', 'aria-label="Lou López Sénéchal, volver arriba"', 'aria-label="Lou López Sénéchal, retour en haut"'),
    ('aria-label="Main"', 'aria-label="Principal"', 'aria-label="Principale"'),
    ('aria-label="Mobile"', 'aria-label="Menú móvil"', 'aria-label="Menu mobile"'),
    ('aria-label="Footer"', 'aria-label="Pie de página"', 'aria-label="Pied de page"'),
    ('aria-label="Open menu"', 'aria-label="Abrir menú"', 'aria-label="Ouvrir le menu"'),
    ('aria-label="Close menu"', 'aria-label="Cerrar menú"', 'aria-label="Fermer le menu"'),
    ('aria-current="location">Home</a>', 'aria-current="location">Inicio</a>', 'aria-current="location">Accueil</a>'),
    ('"#home">Home</a>', '"#home">Inicio</a>', '"#home">Accueil</a>'),
    ('"#about">About</a>', '"#about">Sobre mí</a>', '"#about">À propos</a>'),
    ('"#career">Career</a>', '"#career">Trayectoria</a>', '"#career">Carrière</a>'),
    ('"#highlights">Highlights</a>', '"#highlights">Jugadas</a>', '"#highlights">Temps forts</a>'),
    ('"#contact">Contact</a>', '"#contact">Contacto</a>', '"#contact">Contact</a>'),
    ("</span>Home</a>", "</span>Inicio</a>", "</span>Accueil</a>"),
    ("</span>About</a>", "</span>Sobre mí</a>", "</span>À propos</a>"),
    ("</span>Career</a>", "</span>Trayectoria</a>", "</span>Carrière</a>"),
    ("</span>Highlights</a>", "</span>Jugadas</a>", "</span>Temps forts</a>"),
    ("</span>Contact</a>", "</span>Contacto</a>", "</span>Contact</a>"),
    ("Website by", "Web de", "Site par"),

    # hero
    ('<p class="hero__eyebrow">Basketball player</p>', '<p class="hero__eyebrow">Jugadora de baloncesto</p>', '<p class="hero__eyebrow">Joueuse de basket</p>'),
    ("Same passion.<br />", "Misma pasión.<br />", "Même passion.<br />"),
    ('<span class="hero__dream">Bigger dreams.</span>', '<span class="hero__dream">Sueños más grandes.</span>', '<span class="hero__dream">Des rêves plus grands.</span>'),
    ("\n              About me\n", "\n              Sobre mí\n", "\n              À propos\n"),
    ("\n            Scroll\n", "\n            Desliza\n", "\n            Défiler\n"),

    # section labels
    ("</span>About</p>", "</span>Sobre mí</p>", "</span>À propos</p>"),
    ("</span>Career</p>", "</span>Trayectoria</p>", "</span>Carrière</p>"),
    ("</span>Gallery</p>", "</span>Galería</p>", "</span>Galerie</p>"),
    ("</span>Highlights</p>", "</span>Jugadas</p>", "</span>Temps forts</p>"),
    ("</span>Contact</p>", "</span>Contacto</p>", "</span>Contact</p>"),

    # about
    ("<figcaption>The first years on the court</figcaption>", "<figcaption>Los primeros años en la pista</figcaption>", "<figcaption>Les premières années sur le terrain</figcaption>"),
    ("There’s never a perfect path, a perfect way. <strong>There’s your way.</strong>",
     "Nunca hay un camino perfecto, una manera perfecta. <strong>Está tu manera.</strong>",
     "Il n’y a jamais de chemin parfait, de façon parfaite. <strong>Il y a ta façon.</strong>"),
    ("Lou, speaking to ESPN · 2023", "Lou, en ESPN · 2023", "Lou, sur ESPN · 2023"),
    ("<dt>Born</dt><dd>Guadalajara, Mexico · 1998</dd>", "<dt>Nacimiento</dt><dd>Guadalajara, México · 1998</dd>", "<dt>Naissance</dt><dd>Guadalajara, Mexique · 1998</dd>"),
    ("<dt>Raised</dt><dd>Grenoble, France</dd>", "<dt>Creció en</dt><dd>Grenoble, Francia</dd>", "<dt>A grandi à</dt><dd>Grenoble, France</dd>"),
    ("<dt>Position</dt><dd>Small forward</dd>", "<dt>Posición</dt><dd>Alera</dd>", "<dt>Poste</dt><dd>Ailière</dd>"),
    ("<dt>Height</dt>", "<dt>Altura</dt>", "<dt>Taille</dt>"),
    ("<dt>Speaks</dt><dd>Spanish, French, English</dd>", "<dt>Idiomas</dt><dd>Español, francés, inglés</dd>", "<dt>Langues</dt><dd>Espagnol, français, anglais</dd>"),
    ("<h3>Team first</h3>", "<h3>El equipo, primero</h3>", "<h3>L’équipe d’abord</h3>"),
    ("<p>The goals I enjoy most are the ones we share.</p>", "<p>Los logros que más disfruto son los que compartimos.</p>", "<p>Les réussites que je savoure le plus sont celles qu’on partage.</p>"),
    ("<h3>Adapt</h3>", "<h3>Adaptarme</h3>", "<h3>S’adapter</h3>"),
    ("<p>New countries, new languages, new roles. I settle in quickly, and every move has helped me grow.</p>",
     "<p>Países nuevos, idiomas nuevos, roles nuevos. Me adapto rápido, y cada cambio me ha ayudado a crecer.</p>",
     "<p>Nouveaux pays, nouvelles langues, nouveaux rôles. Je m’adapte vite, et chaque changement m’a aidée à grandir.</p>"),
    ("<h3>Compete</h3>", "<h3>Competir</h3>", "<h3>La compétition</h3>"),
    ("<p>I love to compete. Reaching the top level is hard, and staying there is just as hard.</p>",
     "<p>Me encanta competir. Llegar al máximo nivel es difícil, y mantenerse ahí también.</p>",
     "<p>J’adore la compétition. Atteindre le plus haut niveau est difficile, et y rester l’est tout autant.</p>"),

    # career: when and where
    ('"stage__years">Until 2017<', '"stage__years">Hasta 2017<', '"stage__years">Jusqu’en 2017<'),
    ('"stage__years">Since 2023<', '"stage__years">Desde 2023<', '"stage__years">Depuis 2023<'),
    ('"stage__years">2024–Now<', '"stage__years">2024–hoy<', '"stage__years">Depuis 2024<'),
    ('"stage__place">Grenoble, France<', '"stage__place">Grenoble, Francia<', '"stage__place">Grenoble, France<'),
    ('"stage__place">Dublin, Ireland<', '"stage__place">Dublín, Irlanda<', '"stage__place">Dublin, Irlande<'),
    ('"stage__place">Fairfield, USA<', '"stage__place">Fairfield, EE. UU.<', '"stage__place">Fairfield, États-Unis<'),
    ('"stage__place">Storrs, USA<', '"stage__place">Storrs, EE. UU.<', '"stage__place">Storrs, États-Unis<'),
    ('"stage__place">Dallas, USA<', '"stage__place">Dallas, EE. UU.<', '"stage__place">Dallas, États-Unis<'),
    ('"stage__place">Brno, Czech Republic<', '"stage__place">Brno, República Checa<', '"stage__place">Brno, République tchèque<'),
    ('"stage__place">France<', '"stage__place">Francia<', '"stage__place">France<'),
    ('"stage__place">Alcantarilla, Spain<', '"stage__place">Alcantarilla, España<', '"stage__place">Alcantarilla, Espagne<'),

    # career: leagues, teams, texts
    ("</span>Youth club</p>", "</span>Club de formación</p>", "</span>Club formateur</p>"),
    ("</span>Academy</p>", "</span>Academia</p>", "</span>Académie</p>"),
    ("NCAA Division I · ", "NCAA División I · ", "NCAA Division I · "),
    ("</span>Senior national team</p>", "</span>Selección absoluta</p>", "</span>Équipe nationale A</p>"),
    ("<em>Current club</em>", "<em>Club actual</em>", "<em>Club actuel</em>"),
    ('<h3 class="stage__team">France</h3>', '<h3 class="stage__team">Francia</h3>', '<h3 class="stage__team">France</h3>'),
    ("First club, close to home. Where the game was learned.",
     "Primer club, cerca de casa. Donde aprendió el juego.",
     "Premier club, près de la maison. Là où elle a appris le jeu."),
    ("A year of English and daily practice against the boys.",
     "Un año de inglés y entrenamientos diarios contra chicos.",
     "Une année d’anglais et d’entraînements quotidiens face aux garçons."),
    ("Rookie of the Year in the first season, Player of the Year in the last. Conference champions in 2022, the program’s first title in 24 years.",
     "Novata del Año en su primera temporada, Jugadora del Año en la última. Campeonas de la conferencia en 2022, el primer título del programa en 24 años.",
     "Rookie de l’année lors de sa première saison, joueuse de l’année lors de la dernière. Championnes de conférence en 2022, premier titre du programme en 24 ans."),
    ("One season, 37 games, 37 starts.", "Una temporada, 37 partidos, 37 de titular.", "Une saison, 37 matchs, 37 titularisations."),
    ("Fifth pick of the 2023 draft, and the first player born in Mexico to be selected. A knee operation pushed the debut back to 2024.",
     "Quinta elección del draft de 2023 y la primera jugadora nacida en México en ser seleccionada. Una operación de rodilla retrasó su debut hasta 2024.",
     "Cinquième choix de la draft 2023, et première joueuse née au Mexique à être sélectionnée. Une opération du genou a repoussé ses débuts à 2024."),
    ("First months as a professional.", "Primeros meses como profesional.", "Premiers mois en tant que professionnelle."),
    ("First call-up at 25, for the EuroBasket qualifiers.",
     "Primera convocatoria a los 25 años, para la clasificación del EuroBasket.",
     "Première sélection à 25 ans, pour les qualifications à l’EuroBasket."),
    ("Copa de la Reina in 2025, the club’s first major title, with 27 points in the final. Under contract until 2027.",
     "Copa de la Reina en 2025, el primer gran título del club, con 27 puntos en la final. Con contrato hasta 2027.",
     "La Copa de la Reina en 2025, premier titre majeur du club, avec 27 points en finale. Sous contrat jusqu’en 2027."),

    # career: tables
    ("<caption>Season averages with ", "<caption>Promedios por temporada con ", "<caption>Moyennes par saison avec "),
    ('<th scope="col">Season</th>', '<th scope="col">Temporada</th>', '<th scope="col">Saison</th>'),
    ('<abbr title="Games played">GP</abbr>', '<abbr title="Partidos jugados">PJ</abbr>', '<abbr title="Matchs joués">MJ</abbr>'),
    ('<abbr title="Minutes per game">MIN</abbr>', '<abbr title="Minutos por partido">MIN</abbr>', '<abbr title="Minutes par match">MIN</abbr>'),
    ('<abbr title="Points per game">PTS</abbr>', '<abbr title="Puntos por partido">PTS</abbr>', '<abbr title="Points par match">PTS</abbr>'),
    ('<abbr title="Rebounds per game">REB</abbr>', '<abbr title="Rebotes por partido">REB</abbr>', '<abbr title="Rebonds par match">REB</abbr>'),
    ('<abbr title="Assists per game">AST</abbr>', '<abbr title="Asistencias por partido">AST</abbr>', '<abbr title="Passes décisives par match">PD</abbr>'),
    ('<abbr title="Three-point percentage">3P%</abbr>', '<abbr title="Porcentaje de triples">T3%</abbr>', '<abbr title="Pourcentage à trois points">3P%</abbr>'),
    ("Did not play · knee surgery", "No jugó · operación de rodilla", "N’a pas joué · opération du genou"),
    ("LF Endesa · from January", "LF Endesa · desde enero", "LF Endesa · à partir de janvier"),
    ("LF Endesa · until February, knee injury", "LF Endesa · hasta febrero, lesión de rodilla", "LF Endesa · jusqu’en février, blessure au genou"),
    ("Per-game averages. Regular season unless stated.",
     "Promedios por partido. Liga regular salvo que se indique.",
     "Moyennes par match. Saison régulière sauf mention contraire."),

    # career: honours
    ("<li>MAAC Rookie of the Year · 2019</li>", "<li>Novata del Año de la MAAC · 2019</li>", "<li>Rookie de l’année MAAC · 2019</li>"),
    ("<li>First Team All-MAAC · 2020, 2021, 2022</li>", "<li>Primer quinteto All-MAAC · 2020, 2021, 2022</li>", "<li>Premier cinq All-MAAC · 2020, 2021, 2022</li>"),
    ("<li>MAAC Player of the Year · 2022</li>", "<li>Jugadora del Año de la MAAC · 2022</li>", "<li>Joueuse de l’année MAAC · 2022</li>"),
    ("<li>MAAC Tournament MVP · 2022</li>", "<li>MVP del torneo de la MAAC · 2022</li>", "<li>MVP du tournoi MAAC · 2022</li>"),
    ("<li>First Team All-Big East · 2023</li>", "<li>Primer quinteto All-Big East · 2023</li>", "<li>Premier cinq All-Big East · 2023</li>"),
    ("<li>Big East All-Tournament Team · 2023</li>", "<li>Quinteto ideal del torneo Big East · 2023</li>", "<li>Équipe type du tournoi Big East · 2023</li>"),
    ("<li>No. 5 pick · 2023 WNBA Draft</li>", "<li>Elección n.º 5 · Draft WNBA 2023</li>", "<li>5e choix · Draft WNBA 2023</li>"),
    ("<li>Copa de la Reina Best Five · 2025</li>", "<li>Quinteto ideal de la Copa de la Reina · 2025</li>", "<li>Cinq idéal de la Copa de la Reina · 2025</li>"),

    # captions (photos, gallery, clips)
    ("Photo: ", "Foto: ", "Photo : "),
    ("Footage: ", "Imágenes: ", "Images : "),
    ("Copa de la Reina final · 2025", "Final de la Copa de la Reina · 2025", "Finale de la Copa de la Reina · 2025"),
    ("Copa de la Reina champions · 2025", "Campeonas de la Copa de la Reina · 2025", "Championnes de la Copa de la Reina · 2025"),
    ("Dallas Wings at Seattle · 2024", "Dallas Wings en Seattle · 2024", "Dallas Wings à Seattle · 2024"),
    ("NCAA Tournament · 2022", "Torneo NCAA · 2022", "Tournoi NCAA · 2022"),
    ("<figcaption>France</figcaption>", "<figcaption>Francia</figcaption>", "<figcaption>France</figcaption>"),
    ("Three from the wing, 1:52 to go", "Triple desde el lateral, a 1:52 del final", "Trois points depuis l’aile, à 1:52 de la fin"),
    ("</strong> Transition three <span>", "</strong> Triple en transición <span>", "</strong> Trois points en transition <span>"),
    ("Jumper as the shot clock runs out", "Tiro en suspensión apurando la posesión", "Tir en suspension sur la fin des 24 secondes"),
    ("Drive and finish, on a 26-point night", "Penetración y canasta, en una noche de 26 puntos", "Pénétration et panier, lors d’un match à 26 points"),
    ("</strong> Layup <span>", "</strong> Bandeja <span>", "</strong> Double pas <span>"),
    ("</strong> Three <span>", "</strong> Triple <span>", "</strong> Trois points <span>"),
    ("Crossover and score", "Crossover y canasta", "Crossover et panier"),
    ("And-one drive", "Penetración, canasta y falta", "Pénétration, panier et faute"),
    ("Three for UConn against Ohio State", "Triple con UConn ante Ohio State", "Trois points avec UConn contre Ohio State"),

    # gallery
    ("<legend>Show photos from</legend>", "<legend>Ver fotos de</legend>", "<legend>Voir les photos de</legend>"),
    ("<span>All</span>", "<span>Todas</span>", "<span>Toutes</span>"),
    ('aria-label="Previous photo"', 'aria-label="Foto anterior"', 'aria-label="Photo précédente"'),
    ('aria-label="Next photo"', 'aria-label="Foto siguiente"', 'aria-label="Photo suivante"'),
    ('aria-label="Close"', 'aria-label="Cerrar"', 'aria-label="Fermer"'),

    # contact
    ("For press and partnerships, or just to say hello.",
     "Para prensa y colaboraciones, o simplemente para saludar.",
     "Pour la presse et les partenariats, ou simplement pour dire bonjour."),
    ('<span class="contact__kind">Email</span>', '<span class="contact__kind">Correo</span>', '<span class="contact__kind">E-mail</span>'),

    # alt texts and video labels
    ('alt="Lou López in the black and yellow Hozono Global Jairis kit, holding a basketball on her shoulder and pointing at the camera"',
     'alt="Lou López con la equipación negra y amarilla del Hozono Global Jairis, con un balón al hombro y señalando a la cámara"',
     'alt="Lou López dans la tenue noire et jaune de Hozono Global Jairis, un ballon sur l’épaule, pointant l’objectif"'),
    ('alt="Lou López as a child, number 8, bringing the ball up the court in a youth game"',
     'alt="Lou López de niña, con el número 8, subiendo el balón en un partido de categorías inferiores"',
     'alt="Lou López enfant, numéro 8, remontant le ballon lors d’un match de jeunes"'),
    ('alt="Lou López, number 19, smiling and pointing back at a team-mate after a basket in the 2025 Copa de la Reina final"',
     'alt="Lou López, número 19, sonriendo y señalando a una compañera tras una canasta en la final de la Copa de la Reina 2025"',
     'alt="Lou López, numéro 19, souriante, désignant une coéquipière après un panier en finale de la Copa de la Reina 2025"'),
    ('alt="Lou López celebrating on court in a Fairfield Stags uniform, fists clenched"',
     'alt="Lou López celebrando en la pista con el uniforme de Fairfield Stags, con los puños apretados"',
     'alt="Lou López célébrant sur le terrain sous le maillot des Fairfield Stags, poings serrés"'),
    ('alt="Lou López protecting the ball from a Marquette defender, playing for UConn"',
     'alt="Lou López protegiendo el balón ante una defensora de Marquette, jugando con UConn"',
     'alt="Lou López protégeant le ballon face à une défenseuse de Marquette, sous le maillot de UConn"'),
    ('alt="Lou López, number 8 for the Dallas Wings, rising for a jump shot over a Seattle Storm defender"',
     'alt="Lou López, número 8 de las Dallas Wings, lanzando en suspensión sobre una defensora de Seattle Storm"',
     'alt="Lou López, numéro 8 des Dallas Wings, s’élevant pour un tir en suspension face à une défenseuse du Seattle Storm"'),
    ('alt="Lou López, number 11 in the purple Žabiny Brno kit, shooting a jumper over a defender"',
     'alt="Lou López, número 11 con la equipación morada del Žabiny Brno, lanzando en suspensión sobre una defensora"',
     'alt="Lou López, numéro 11 dans la tenue violette du Žabiny Brno, tirant en suspension face à une défenseuse"'),
    ('alt="Lou López bringing the ball up the court for France, number 8"',
     'alt="Lou López subiendo el balón con Francia, con el número 8"',
     'alt="Lou López remontant le ballon avec l’équipe de France, numéro 8"'),
    ('alt="Lou López kissing the Copa de la Reina trophy on court under falling confetti"',
     'alt="Lou López besando el trofeo de la Copa de la Reina en la pista bajo una lluvia de confeti"',
     'alt="Lou López embrassant le trophée de la Copa de la Reina sur le terrain sous une pluie de confettis"'),
    ('alt="Lou López, number 19 in the black Hozono Global Jairis kit, standing on court with her hands on her hips"',
     'alt="Lou López, número 19 con la equipación negra del Hozono Global Jairis, en la pista con las manos en la cintura"',
     'alt="Lou López, numéro 19 dans la tenue noire de Hozono Global Jairis, sur le terrain, les mains sur les hanches"'),
    ('alt="Lou López, number 11 for UConn, rising for a jump shot over a Georgetown defender"',
     'alt="Lou López, número 11 de UConn, lanzando en suspensión sobre una defensora de Georgetown"',
     'alt="Lou López, numéro 11 de UConn, s’élevant pour un tir en suspension face à une défenseuse de Georgetown"'),
    ('alt="The Hozono Global Jairis squad lifting the 2025 Copa de la Reina trophy on court under falling confetti"',
     'alt="La plantilla del Hozono Global Jairis levantando el trofeo de la Copa de la Reina 2025 bajo una lluvia de confeti"',
     'alt="L’équipe de Hozono Global Jairis soulevant le trophée de la Copa de la Reina 2025 sous une pluie de confettis"'),
    ('alt="Lou López smiling on the Dallas Wings bench in a black Texas warm-up shirt"',
     'alt="Lou López sonriendo en el banquillo de las Dallas Wings con una camiseta negra de calentamiento de Texas"',
     'alt="Lou López souriante sur le banc des Dallas Wings, en maillot d’échauffement noir Texas"'),
    ('alt="Lou López laughing during a warm-up with Hozono Global Jairis"',
     'alt="Lou López riendo durante un calentamiento con el Hozono Global Jairis"',
     'alt="Lou López riant pendant un échauffement avec Hozono Global Jairis"'),
    ('alt="Lou López looking across the court during a home game in Alcantarilla"',
     'alt="Lou López mirando la pista durante un partido en casa en Alcantarilla"',
     'alt="Lou López regardant le terrain lors d’un match à domicile à Alcantarilla"'),
    ('alt="Lou López, number 11 for Fairfield, releasing a jump shot over a Monmouth defender"',
     'alt="Lou López, número 11 de Fairfield, soltando un tiro en suspensión sobre una defensora de Monmouth"',
     'alt="Lou López, numéro 11 de Fairfield, déclenchant un tir en suspension face à une défenseuse de Monmouth"'),
    ('alt="Lou López driving to the basket for UConn against Duke"',
     'alt="Lou López penetrando hacia el aro con UConn ante Duke"',
     'alt="Lou López attaquant le cercle avec UConn face à Duke"'),
    ('alt="Lou López protecting the ball from a Marquette defender"',
     'alt="Lou López protegiendo el balón ante una defensora de Marquette"',
     'alt="Lou López protégeant le ballon face à une défenseuse de Marquette"'),
    ('alt="Lou López, number 11, with her arms out wide at Villanova"',
     'alt="Lou López, número 11, con los brazos abiertos en Villanova"',
     'alt="Lou López, numéro 11, les bras grands ouverts à Villanova"'),
    ('alt="Lou López slapping hands with a UConn teammate"',
     'alt="Lou López chocando la mano con una compañera de UConn"',
     'alt="Lou López tapant dans la main d’une coéquipière de UConn"'),
    ('alt="Lou López talking with two UConn teammates during a game"',
     'alt="Lou López hablando con dos compañeras de UConn durante un partido"',
     'alt="Lou López discutant avec deux coéquipières de UConn pendant un match"'),
    ('alt="Lou López shooting over a defender for Fairfield at Indiana"',
     'alt="Lou López lanzando sobre una defensora con Fairfield en Indiana"',
     'alt="Lou López tirant face à une défenseuse avec Fairfield à Indiana"'),
    ('alt="Lou López going up for a shot against Texas in the NCAA Tournament"',
     'alt="Lou López subiendo a tirar ante Texas en el Torneo NCAA"',
     'alt="Lou López s’élevant pour tirer face à Texas lors du Tournoi NCAA"'),
    ('alt="Lou López celebrating on court with her fists clenched"',
     'alt="Lou López celebrando en la pista con los puños apretados"',
     'alt="Lou López célébrant sur le terrain, poings serrés"'),
    ('alt="Lou López finishing a layup for Fairfield"',
     'alt="Lou López anotando una bandeja con Fairfield"',
     'alt="Lou López concluant un double pas avec Fairfield"'),
    ('alt="Lou López rising for a jump shot for Fairfield"',
     'alt="Lou López elevándose para un tiro en suspensión con Fairfield"',
     'alt="Lou López s’élevant pour un tir en suspension avec Fairfield"'),
    ('alt="Lou López driving past a Siena defender"',
     'alt="Lou López superando a una defensora de Siena"',
     'alt="Lou López débordant une défenseuse de Siena"'),
    ('alt="Lou López shooting a jumper for Fairfield"',
     'alt="Lou López lanzando en suspensión con Fairfield"',
     'alt="Lou López tirant en suspension avec Fairfield"'),
    ('alt="Lou López, number 8 in the white Dallas Wings uniform, waiting on court during a game"',
     'alt="Lou López, número 8 con el uniforme blanco de las Dallas Wings, esperando en la pista durante un partido"',
     'alt="Lou López, numéro 8 dans la tenue blanche des Dallas Wings, attendant sur le terrain pendant un match"'),
    ('aria-label="Lou López hitting a three from the wing with 1:52 to go in the 2025 Copa de la Reina final, then celebrating"',
     'aria-label="Lou López anotando un triple desde el lateral a 1:52 del final de la Copa de la Reina 2025, y celebrándolo"',
     'aria-label="Lou López marquant un trois points depuis l’aile à 1:52 de la fin de la finale de la Copa de la Reina 2025, puis célébrant"'),
    ('aria-label="Lou López pulling up for a three in transition in the Copa de la Reina final"',
     'aria-label="Lou López lanzando un triple en transición en la final de la Copa de la Reina"',
     'aria-label="Lou López prenant un trois points en transition en finale de la Copa de la Reina"'),
    ('aria-label="Lou López scoring a jump shot in the paint as the shot clock runs out in the Copa de la Reina final"',
     'aria-label="Lou López anotando un tiro en suspensión en la zona apurando la posesión en la final de la Copa de la Reina"',
     'aria-label="Lou López marquant un tir en suspension dans la raquette sur la fin des 24 secondes en finale de la Copa de la Reina"'),
    ('aria-label="Lou López driving and finishing at the rim against Perfumerías Avenida"',
     'aria-label="Lou López penetrando y anotando junto al aro ante Perfumerías Avenida"',
     'aria-label="Lou López pénétrant et concluant au cercle face à Perfumerías Avenida"'),
    ('aria-label="Lou López laying the ball in against Perfumerías Avenida"',
     'aria-label="Lou López anotando una bandeja ante Perfumerías Avenida"',
     'aria-label="Lou López marquant un double pas face à Perfumerías Avenida"'),
    ('aria-label="Lou López making a three-pointer against Perfumerías Avenida"',
     'aria-label="Lou López anotando un triple ante Perfumerías Avenida"',
     'aria-label="Lou López marquant un trois points face à Perfumerías Avenida"'),
    ('aria-label="Lou López beating her defender with a crossover and scoring"',
     'aria-label="Lou López superando a su defensora con un crossover y anotando"',
     'aria-label="Lou López éliminant sa défenseuse sur un crossover avant de marquer"'),
    ('aria-label="Lou López scoring through contact against Perfumerías Avenida"',
     'aria-label="Lou López anotando con contacto ante Perfumerías Avenida"',
     'aria-label="Lou López marquant malgré le contact face à Perfumerías Avenida"'),
    ('aria-label="Lou López making a three for UConn against Ohio State in the 2023 Sweet 16"',
     'aria-label="Lou López anotando un triple con UConn ante Ohio State en el Sweet 16 de 2023"',
     'aria-label="Lou López marquant un trois points avec UConn face à Ohio State au Sweet 16 2023"'),
]

PHOTO_OF = {"es": "Foto {n} de {t}", "fr": "Photo {n} sur {t}"}


def build(src, lang):
    col = LANGS.index(lang)
    out = src
    missing = []

    # statements, in page order
    found = list(re.finditer(r'<h2 class="statement">.*?</h2>', out, re.S))
    if len(found) != len(STATEMENTS):
        sys.exit(f"Expected {len(STATEMENTS)} statements, found {len(found)}: update STATEMENTS")
    for m, st in reversed(list(zip(found, STATEMENTS))):
        out = out[: m.start()] + statement(st[lang]) + out[m.end():]

    # chapters
    for en, tr in CHAPTERS.items():
        title, text = tr[lang]
        pat = re.compile(r"<h3>" + re.escape(en) + r"</h3>(\s*<p>).*?(</p>)", re.S)
        if not pat.search(out):
            missing.append(f"chapter: {en}")
            continue
        out = pat.sub(lambda m: f"<h3>{title}</h3>{m.group(1)}\n                  {text}\n                {m.group(2)}", out, count=1)

    # every other text, longest first so a short key never breaks a long one
    for row in sorted(T, key=lambda r: -len(r[0])):
        if row[0] not in out:
            missing.append(row[0])
            continue
        out = out.replace(row[0], row[col])

    if missing:
        sys.exit("Not found in index.html (update scripts/idiomas.py):\n  " + "\n  ".join(missing))

    out = re.sub(r'aria-label="Photo (\d+) of (\d+)"', lambda m: 'aria-label="' + PHOTO_OF[lang].format(n=m[1], t=m[2]) + '"', out)

    # page language, switcher, and paths one folder down
    out = out.replace('<html lang="en">', f'<html lang="{lang}">', 1)
    out = re.sub(r'<nav class="lang".*?</nav>', switcher(lang), out, flags=re.S)
    out = re.sub(r'((?:src|href|poster)=")((?:img|css|fonts)/)', r"\1../\2", out)
    return out


def main():
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        src = f.read()

    # keep the English page's own switcher and alternates in step
    src2 = re.sub(r'<nav class="lang".*?</nav>', switcher("en"), src, flags=re.S)
    src2 = re.sub(r'(<link rel="alternate" hreflang="[^"]+" href="[^"]*" />\s*)+', alternates() + "\n    ", src2)
    if src2 != src:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(src2)
        src = src2

    for lang in ("es", "fr"):
        page = build(src, lang)
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        with open(os.path.join(ROOT, lang, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
        print(f"{lang}/index.html written")


if __name__ == "__main__":
    main()
