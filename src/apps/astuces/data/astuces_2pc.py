"""Astuces de 2ème Bac PC/SVT — les 7 chapitres qui ont des exercices et des devoirs sur le site (30/11/2026).
Niveau à part : programme PC/SVT (pas d'arc tangente, de Rolle, d'accroissements finis, de suites adjacentes), et
« fonction réciproque », jamais « bijection » (règle de Natsu, 19/11/2026). Choisies à partir des questions du site.

Même format que astuces_2sm.py ; `sur_le_site` renvoie aux questions par numéro de contenu et id de bloc.
"""
NIVEAU = '2ème Bac PC/SVT'

LC = 'Limites et continuité'
DE = 'Dérivation et étude des fonctions'
SU = 'Suites numériques'
PR = 'Fonctions primitives'
LN = 'Fonctions logarithmiques'
EX = 'Fonctions exponentielles'
CX = 'Nombres complexes'


def q(contenu, bloc, note=''):
    r = {'id': contenu, 'bloc': bloc}
    if note:
        r['note'] = note
    return r


ASTUCES = [
    # ───────────────────────────── Limites et continuité
    {
        'slug': '2pc-unique-solution', 'chapitre': LC,
        'type_question': 'Équation f(x) = 0 : une unique solution', 'technique': 'TVI et stricte monotonie',
        'titre': r'Montrer que $f(x) = 0$ a une unique solution $\alpha$ dans $]1, 2[$',
        'resume': r'Continue + strictement monotone + changement de signe : une seule solution.',
        'signaux': [r'« Montrer que l’équation $f(x) = 0$ admet une unique solution $\alpha$ dans… ».'],
        'pourquoi': r'Le TVI donne au moins une solution quand $f(a)$ et $f(b)$ sont de signes contraires ; la stricte '
                    r'monotonie empêche $f$ de repasser par $0$ : la solution est unique.',
        'methode': [r'Dire que $f$ est continue sur $[a, b]$.',
                    r'Dire que $f$ est strictement monotone sur $[a, b]$ (tableau de variations).',
                    r'Calculer $f(a)$ et $f(b)$ et vérifier $f(a) \times f(b) < 0$.',
                    r'Conclure : une unique solution $\alpha \in ]a, b[$.'],
        'exemple_enonce': r'Montrer que $x^3 + 2x - 5 = 0$ a une unique solution dans $]1, 2[$.',
        'exemple_solution': r'$f(x) = x^3 + 2x - 5$ est continue et strictement croissante sur $[1, 2]$ (somme de fonctions croissantes).</p><p>'
                            r'$f(1) = -2 < 0$ et $f(2) = 7 > 0$.</p><p>Donc l’équation a une unique solution $\alpha$ dans $]1, 2[$.',
        'piege': 'Oublier la stricte monotonie : le TVI seul ne donne pas l’unicité.',
        'sur_le_site': [q(778, 'dc1-2pc-2026-belkhatir-b8'), q(669, 'serie-continuite-reciproque-ex12-b4-1')],
    },
    {
        'slug': '2pc-fonction-reciproque-intervalle', 'chapitre': LC,
        'type_question': 'Fonction réciproque', 'technique': 'Continue et strictement monotone',
        'titre': r'Montrer que $f$ admet une fonction réciproque définie sur un intervalle $J$',
        'resume': r'$f$ continue et strictement monotone sur $I$ : elle a une réciproque définie sur $J = f(I)$.',
        'signaux': [r'« Montrer que $f$ admet une fonction réciproque $f^{-1}$ définie sur un intervalle $J$ à déterminer ».'],
        'pourquoi': r'Une fonction continue et strictement monotone prend chaque valeur de $f(I)$ une seule fois : chaque $y$ '
                    r'de $J$ a un seul antécédent, ce qui définit $f^{-1}(y)$. $J$ se lit dans le tableau de variations.',
        'methode': [r'Justifier la continuité et la stricte monotonie de $f$ sur $I$.',
                    r'Calculer $J = f(I)$ avec les valeurs et les limites aux bornes (croissante : $[f(a), \lim_b f[$ ; décroissante : dans l’autre sens).',
                    r'Conclure : $f$ admet une fonction réciproque définie sur $J$.'],
        'exemple_enonce': r'$f(x) = \sqrt{x} + x$ sur $[0, +\infty[$. Montrer que $f$ admet une fonction réciproque.',
        'exemple_solution': r'$f$ est continue et strictement croissante (somme de deux fonctions strictement croissantes).</p><p>'
                            r'$f(0) = 0$ et $\lim\limits_{x \to +\infty} f(x) = +\infty$, donc $J = [0, +\infty[$.</p><p>'
                            r'Donc $f$ admet une fonction réciproque définie sur $[0, +\infty[$.',
        'piege': r'Écrire $J = [f(a), f(b)]$ pour une fonction décroissante : les bornes sont inversées.',
        'sur_le_site': [q(778, 'dc1-2pc-2026-belkhatir-b21'), q(697, 'haddar-lc-ex16-b4')],
    },
    {
        'slug': '2pc-limite-conjuguee', 'chapitre': LC,
        'type_question': 'Forme indéterminée avec une racine', 'technique': 'Expression conjuguée',
        'titre': r'Calculer une limite avec $\sqrt{1 - x} - 1$',
        'resume': r'Multiplie par la conjuguée : $\sqrt{A} - B = \dfrac{A - B^2}{\sqrt{A} + B}$.',
        'signaux': [r'« $\dfrac{0}{0}$ » ou « $\infty - \infty$ » avec une racine carrée.',
                    r'« Vérifier que $f(x) = \dfrac{-1}{1 + \sqrt{1 - x}}$ » : la conjuguée est déjà faite.'],
        'pourquoi': 'La différence d’une racine et d’un nombre est indéterminée ; la conjuguée la transforme en quotient '
                    'dont le dénominateur est une somme, sans indétermination.',
        'methode': [r'Multiplier numérateur et dénominateur par la conjuguée ($\sqrt{A} + B$).',
                    r'Simplifier : $(\sqrt{A} - B)(\sqrt{A} + B) = A - B^2$.',
                    'Calculer la limite de la nouvelle expression.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to 0} \dfrac{\sqrt{1 + x} - 1}{x}$.',
        'exemple_solution': r'$\dfrac{\sqrt{1 + x} - 1}{x} = \dfrac{1 + x - 1}{x(\sqrt{1 + x} + 1)} = \dfrac{1}{\sqrt{1 + x} + 1}$.</p><p>'
                            r'Donc la limite vaut $\dfrac{1}{2}$.',
        'piege': r'Multiplier seulement le numérateur : l’expression change de valeur.',
        'sur_le_site': [q(778, 'dc1-2pc-2026-belkhatir-b4-1'), q(680, 'continuite-soir-ex5-b2')],
    },
    {
        'slug': '2pc-prolongement', 'chapitre': LC,
        'type_question': 'Prolongement par continuité', 'technique': 'Limite finie au point',
        'titre': r'Prolonger $\dfrac{x^3 - 2x - 4}{x - 2}$ par continuité en $2$',
        'resume': r'Si la limite en $a$ est un réel $\ell$, on prolonge en posant $f(a) = \ell$.',
        'signaux': [r'« Montrer que $f$ admet un prolongement par continuité en $a$ et le déterminer ».'],
        'pourquoi': r'$f$ n’est pas définie en $a$, mais si elle a une limite finie $\ell$, la nouvelle fonction égale à $f$ '
                    r'ailleurs et à $\ell$ en $a$ est continue en $a$.',
        'methode': [r'Calculer $\lim\limits_{x \to a} f(x)$ (souvent une forme $\dfrac{0}{0}$ : factoriser par $(x - a)$ ou conjuguée).',
                    r'Vérifier que la limite est un réel $\ell$.',
                    r'Définir le prolongement : $g(x) = f(x)$ si $x \neq a$, $g(a) = \ell$.'],
        'exemple_enonce': r'Prolonger $f(x) = \dfrac{x^2 - 9}{x - 3}$ par continuité en $3$.',
        'exemple_solution': r'Pour $x \neq 3$ : $f(x) = x + 3$, donc $\lim\limits_{x \to 3} f(x) = 6$.</p><p>'
                            r'Donc le prolongement est $g(x) = f(x)$ pour $x \neq 3$ et $g(3) = 6$.',
        'piege': 'Oublier d’écrire la définition complète du prolongement (les deux cas).',
        'sur_le_site': [q(681, 'continuite-soir-ex6-b2'), q(680, 'continuite-soir-ex5-b2')],
    },

    # ───────────────────────────── Dérivation et étude des fonctions
    {
        'slug': '2pc-derivabilite-droite', 'chapitre': DE,
        'type_question': 'Dérivabilité en un point et interprétation', 'technique': 'Limite du taux d’accroissement',
        'titre': r'Étudier la dérivabilité de $f$ à droite en $1$ et interpréter',
        'resume': r'Calcule $\lim\limits_{x \to 1^+} \dfrac{f(x) - f(1)}{x - 1}$ : un réel = demi-tangente de pente ce réel ; $\pm\infty$ = demi-tangente verticale.',
        'signaux': [r'Une racine $\sqrt{x - 1}$ ou une valeur absolue qui s’annule au point étudié.',
                    r'« Donner une interprétation géométrique du résultat ».'],
        'pourquoi': r'La dérivée à droite est la limite du taux d’accroissement. Au point où une racine s’annule, ce taux '
                    r'contient souvent $\dfrac{1}{\sqrt{x - 1}}$, qui tend vers l’infini : la courbe y a une tangente verticale.',
        'methode': [r'Écrire le taux $\dfrac{f(x) - f(a)}{x - a}$ et le simplifier ($\dfrac{\sqrt{x - a}}{x - a} = \dfrac{1}{\sqrt{x - a}}$).',
                    r'Limite réelle $\ell$ : dérivable, demi-tangente de coefficient directeur $\ell$.',
                    r'Limite infinie : non dérivable, demi-tangente verticale.'],
        'exemple_enonce': r'$f(x) = x + \sqrt{x - 1}$. Dérivabilité à droite en $1$ ?',
        'exemple_solution': r'$\dfrac{f(x) - f(1)}{x - 1} = 1 + \dfrac{\sqrt{x - 1}}{x - 1} = 1 + \dfrac{1}{\sqrt{x - 1}} \to +\infty$.</p><p>'
                            r'Donc $f$ n’est pas dérivable à droite en $1$ : la courbe a une demi-tangente verticale en ce point.',
        'piege': r'Dériver la formule puis remplacer $x$ par $1$ : la formule de $f’$ n’est valable que là où $f$ est dérivable.',
        'sur_le_site': [q(693, 'haddar-lc-ex1-b3'), q(655, 'etude-fonctions-2pc-exercices-ex4-b3-2'), q(1327, 'ds2-2pc-2026-hammani-b6-1')],
    },
    {
        'slug': '2pc-branches-infinies', 'chapitre': DE,
        'type_question': 'Branches infinies', 'technique': r'Limites de f(x)/x puis de f(x) − ax',
        'titre': 'Étudier la branche infinie de la courbe en +∞',
        'resume': r'$\dfrac{f(x)}{x} \to a$ puis $f(x) - ax \to b$ : asymptote $y = ax + b$ ; sinon branche parabolique.',
        'signaux': [r'« Étudier la branche infinie de $(C_f)$ au voisinage de $+\infty$ », avec $\lim f = \pm\infty$.'],
        'pourquoi': 'On compare la courbe à des droites : d’abord la direction ($a$), puis la position ($b$). Chaque limite '
                    'possible correspond à un type de branche, qu’on reconnaît sans dessiner.',
        'methode': [r'$\lim f(x) = \ell$ réel : asymptote horizontale $y = \ell$.',
                    r'$\lim f(x) = \pm\infty$ : calculer $\lim \dfrac{f(x)}{x}$. Si $\pm\infty$ : branche parabolique de direction $(Oy)$ ; si $0$ : direction $(Ox)$.',
                    r'Si $\dfrac{f(x)}{x} \to a \neq 0$ : calculer $\lim (f(x) - ax)$. Si $b$ réel : asymptote $y = ax + b$ ; si $\pm\infty$ : direction $y = ax$.'],
        'exemple_enonce': r'$f(x) = x - 2\sqrt{x}$. Branche infinie en $+\infty$ ?',
        'exemple_solution': r'$\dfrac{f(x)}{x} = 1 - \dfrac{2}{\sqrt{x}} \to 1$ et $f(x) - x = -2\sqrt{x} \to -\infty$.</p><p>'
                            r'Donc la courbe a une branche parabolique de direction la droite $y = x$.',
        'piege': r'S’arrêter à $\dfrac{f(x)}{x} \to 1$ et conclure « asymptote $y = x$ ».',
        'sur_le_site': [q(693, 'haddar-lc-ex1-b4'), q(656, 'etude-fonctions-2pc-exercices-ex5-b4')],
    },
    {
        'slug': '2pc-concavite', 'chapitre': DE,
        'type_question': 'Concavité et point d’inflexion', 'technique': 'Signe de la dérivée seconde',
        'titre': 'Étudier la concavité et trouver un point d’inflexion',
        'resume': r'$f’’ > 0$ : convexe ; $f’’ < 0$ : concave ; $f’’$ s’annule en changeant de signe : point d’inflexion.',
        'signaux': [r'« Étudier la concavité de $(C_f)$ », « montrer que $(C)$ admet un point d’inflexion ».'],
        'pourquoi': r'$f’’$ dit si la pente augmente (courbe « tournée vers le haut ») ou diminue. Là où ça change, la courbe '
                    r'traverse sa tangente : c’est le point d’inflexion.',
        'methode': [r'Calculer $f’’(x)$ et le factoriser.', 'Tableau de signes de $f’’$.',
                    r'Point d’inflexion : là où $f’’$ s’annule EN CHANGEANT DE SIGNE ; donner ses coordonnées $(x_0, f(x_0))$.'],
        'exemple_enonce': r'$f(x) = x^3 - 3x^2 + 3x - 2$. Concavité et point d’inflexion ?',
        'exemple_solution': r'$f’(x) = 3x^2 - 6x + 3$, $f’’(x) = 6x - 6 = 6(x - 1)$.</p><p>'
                            r'$f’’ < 0$ sur $]-\infty, 1[$ (concave), $f’’ > 0$ sur $]1, +\infty[$ (convexe).</p><p>'
                            r'Donc $I(1, f(1)) = (1, -1)$ est un point d’inflexion.',
        'piege': r'Prendre un point où $f’’ = 0$ sans changement de signe : ce n’est pas un point d’inflexion.',
        'sur_le_site': [q(652, 'etude-fonctions-2pc-exercices-ex1-b2'), q(652, 'etude-fonctions-2pc-exercices-ex1-b3')],
    },

    # ───────────────────────────── Suites
    {
        'slug': '2pc-suite-auxiliaire', 'chapitre': SU,
        'type_question': r'Exprimer u_n et sa limite', 'technique': 'Suite auxiliaire',
        'titre': r'Utiliser $v_n = \dfrac{1}{u_n - 5}$ pour trouver la limite de $(u_n)$',
        'resume': r'Montre que $(v_n)$ est arithmétique ou géométrique, écris $v_n$, puis isole $u_n$.',
        'signaux': [r'« On pose $v_n = \ldots$. Montrer que $(v_n)$ est arithmétique (géométrique) », puis « en déduire la limite de $(u_n)$ ».'],
        'pourquoi': r'$(u_n)$ est donnée par une récurrence qu’on ne sait pas résoudre ; $(v_n)$ est choisie pour avoir une '
                    r'formule simple. On l’inverse pour retrouver $u_n$ et sa limite.',
        'methode': [r'Calculer $v_{n+1}$ en remplaçant $u_{n+1}$, puis simplifier.',
                    r'Obtenir $v_{n+1} - v_n = r$ ou $v_{n+1} = q\,v_n$.',
                    r'Écrire $v_n$ en fonction de $n$, isoler $u_n$, puis passer à la limite ($q^n \to 0$ si $|q| < 1$).'],
        'exemple_enonce': r'$u_{n+1} = \dfrac{1}{3}u_n + 2$, $u_0 = 1$, et $v_n = u_n - 3$. Limite de $(u_n)$ ?',
        'exemple_solution': r'$v_{n+1} = \dfrac{1}{3}u_n - 1 = \dfrac{1}{3}v_n$ : géométrique de raison $\dfrac{1}{3}$, $v_0 = -2$.</p><p>'
                            r'$u_n = 3 - 2\left(\dfrac{1}{3}\right)^n$, et $\left(\dfrac{1}{3}\right)^n \to 0$.</p><p>Donc $\lim u_n = 3$.',
        'piege': r'Vérifier sur $v_0$, $v_1$, $v_2$ seulement : il faut le calcul général de $v_{n+1}$.',
        'sur_le_site': [q(1327, 'ds2-2pc-2026-hammani-b18-1'), q(1327, 'ds2-2pc-2026-hammani-b18-3'), q(1208, 'ds2-2pc-2015-noufal-b6-2')],
    },
    {
        'slug': '2pc-monotone-bornee', 'chapitre': SU,
        'type_question': 'Montrer qu’une suite converge', 'technique': 'Monotone et bornée',
        'titre': r'Montrer que $(u_n)$ est décroissante et en déduire qu’elle converge',
        'resume': 'Décroissante et minorée (ou croissante et majorée) : elle converge.',
        'signaux': [r'« Montrer que $(u_n)$ est décroissante. En déduire qu’elle est convergente », après un encadrement.'],
        'pourquoi': r'Une suite qui descend sans jamais passer sous un nombre fixe finit par se stabiliser : elle a une limite. '
                    r'Le minorant vient souvent de la question précédente.',
        'methode': [r'Monotonie : signe de $u_{n+1} - u_n$ (ou récurrence).',
                    r'Minorant (ou majorant) : souvent déjà prouvé par récurrence.',
                    'Conclure : décroissante et minorée, donc convergente.'],
        'exemple_enonce': r'$(u_n)$ est décroissante et $u_n \geq 2$ pour tout $n$. Que dire de $(u_n)$ ?',
        'exemple_solution': r'$(u_n)$ est décroissante et minorée par $2$.</p><p>Donc $(u_n)$ est convergente (et sa limite est $\geq 2$).',
        'piege': 'Croire que la limite est le minorant : la limite est seulement supérieure ou égale à lui.',
        'sur_le_site': [q(1327, 'ds2-2pc-2026-hammani-b17'), q(1209, 'ds2-2pc-2015-gr2-b3-2'), q(1208, 'ds2-2pc-2015-noufal-b5-3')],
    },
    {
        'slug': '2pc-limite-point-fixe', 'chapitre': SU,
        'type_question': r'Limite d’une suite u(n+1) = f(u(n))', 'technique': 'La limite vérifie f(ℓ) = ℓ',
        'titre': r'Calculer la limite de $u_{n+1} = f(u_n)$ en justifiant',
        'resume': r'Si $(u_n)$ converge vers $\ell$ et $f$ est continue, alors $f(\ell) = \ell$ : résous cette équation.',
        'signaux': [r'« Déterminer $\lim u_n$ en justifiant soigneusement », après « $(u_n)$ est convergente ».'],
        'pourquoi': r'En passant à la limite dans $u_{n+1} = f(u_n)$, les deux membres tendent vers $\ell$ et $f(\ell)$ '
                    r'(continuité de $f$). La limite est donc une solution de $f(x) = x$ ; l’encadrement de $u_n$ choisit la bonne.',
        'methode': [r'Justifier : $(u_n)$ converge, $f$ est continue sur l’intervalle $I$ et $f(I) \subset I$, $u_0 \in I$.',
                    r'Résoudre $f(x) = x$ dans $I$.',
                    'Garder la solution compatible avec l’encadrement ou la monotonie de la suite.'],
        'exemple_enonce': r'$u_{n+1} = \sqrt{u_n + 6}$, $u_0 = 0$, $(u_n)$ croissante et majorée par $3$. Limite ?',
        'exemple_solution': r'$f(x) = \sqrt{x + 6}$ est continue sur $[0, 3]$ et $f([0, 3]) \subset [0, 3]$. La limite $\ell$ vérifie $\sqrt{\ell + 6} = \ell$.</p><p>'
                            r'$\ell^2 - \ell - 6 = 0$ donne $\ell = 3$ ou $\ell = -2$ ; or $\ell \geq 0$.</p><p>Donc $\lim u_n = 3$.',
        'piege': r'Garder une solution de $f(x) = x$ hors de l’intervalle où vit la suite.',
        'sur_le_site': [q(779, 'dst-etude-fonctions-2pc-belkhatir-b30'), q(638, 'ds-2pc-suites-fidni-3-b22-4')],
    },

    # ───────────────────────────── Primitives
    {
        'slug': '2pc-primitive-tan', 'chapitre': PR,
        'type_question': 'Primitive avec tan', 'technique': r'Faire apparaître 1 + tan² x',
        'titre': r'Trouver une primitive de $\tan^2 x$',
        'resume': r'$\tan^2 x = (1 + \tan^2 x) - 1$ et $(\tan x)’ = 1 + \tan^2 x$.',
        'signaux': [r'$\tan^2 x$, $\tan^4 x(1 + \tan^2 x)$…'],
        'pourquoi': r'$1 + \tan^2 x$ est la dérivée de $\tan x$ : avec $u = \tan x$, on reconnaît $u’$ ou $u’u^n$, '
                    r'dont on connaît les primitives.',
        'methode': [r'Faire apparaître le facteur $1 + \tan^2 x$ (ajouter et retrancher $1$).',
                    r'Reconnaître $u’u^n$ avec $u = \tan x$ : primitive $\dfrac{u^{n+1}}{n + 1}$.',
                    'Vérifier en dérivant.'],
        'exemple_enonce': r'Primitive de $f(x) = \tan^2 x$ sur $\left]-\dfrac{\pi}{2}, \dfrac{\pi}{2}\right[$.',
        'exemple_solution': r'$f(x) = (1 + \tan^2 x) - 1$.</p><p>Donc $F(x) = \tan x - x$ est une primitive de $f$.',
        'piege': r'Écrire $\dfrac{\tan^3 x}{3}$ pour $\tan^2 x$ : il manque le facteur $1 + \tan^2 x$.',
        'sur_le_site': [q(1210, 'ds2-2pc-2015-hammani-b12'), q(980, 'primitives-2pc-fidni-ex20-b2')],
    },
    {
        'slug': '2pc-primitive-reecrire', 'chapitre': PR,
        'type_question': 'Primitive d’un produit', 'technique': 'Réécrire pour faire apparaître u′uⁿ',
        'titre': r'Trouver une primitive de $x\sqrt{x - 1}$',
        'resume': r'Écris $x = (x - 1) + 1$ : on obtient $(x - 1)^{3/2} + (x - 1)^{1/2}$.',
        'signaux': [r'Un produit sans formule directe : $x\sqrt{x - 1}$, $\dfrac{x}{(x + 1)^2}$…'],
        'pourquoi': r'Il n’y a pas de formule pour une primitive d’un produit. En réécrivant $x$ avec le même $u = x - 1$, '
                    r'chaque morceau devient $u’u^n$ (ici $u’ = 1$).',
        'methode': [r'Exprimer le facteur gênant avec $u$ : $x = u + 1$.',
                    r'Développer : somme de termes $u^n$ (avec $n$ éventuellement fractionnaire ou négatif).',
                    r'Primitiver chaque terme : $u^n \to \dfrac{u^{n+1}}{n + 1}$ (ici $u’ = 1$).'],
        'exemple_enonce': r'Primitive de $f(x) = \dfrac{x}{(x + 1)^2}$ sur $]-1, +\infty[$.',
        'exemple_solution': r'$f(x) = \dfrac{(x + 1) - 1}{(x + 1)^2} = \dfrac{1}{x + 1} - \dfrac{1}{(x + 1)^2}$.</p><p>'
                            r'Donc $F(x) = \ln(x + 1) + \dfrac{1}{x + 1}$ est une primitive de $f$.',
        'piege': r'Primitiver un produit en multipliant les primitives : $\left(\dfrac{x^2}{2}\right) \times \ldots$ est faux.',
        'sur_le_site': [q(1210, 'ds2-2pc-2015-hammani-b11')],
    },

    # ───────────────────────────── Logarithme
    {
        'slug': '2pc-ln-domaine', 'chapitre': LN,
        'type_question': 'Domaine de définition avec ln', 'technique': 'Ce qui est dans ln doit être > 0',
        'titre': r'Déterminer $D_f$ quand $f$ contient un $\ln$',
        'resume': r'Écris « l’intérieur de chaque $\ln$ $> 0$ » et « dénominateur $\neq 0$ », puis résous.',
        'signaux': [r'« Déterminer $D_f$ » avec $\ln(u(x))$, ou un $\ln$ au dénominateur.'],
        'pourquoi': r'$\ln$ n’est défini que sur $]0, +\infty[$. Un $\ln$ au dénominateur ajoute une condition : '
                    r'$\ln u \neq 0$, c’est-à-dire $u \neq 1$.',
        'methode': [r'Lister les conditions : $u(x) > 0$ pour chaque $\ln(u(x))$ ; dénominateur $\neq 0$.',
                    r'Résoudre chaque condition (tableau de signes si besoin).',
                    'Prendre l’intersection des ensembles obtenus.'],
        'exemple_enonce': r'Domaine de $f(x) = \dfrac{1}{1 - 2\ln x}$.',
        'exemple_solution': r'Il faut $x > 0$ et $1 - 2\ln x \neq 0$, soit $\ln x \neq \dfrac{1}{2}$, soit $x \neq \sqrt{e}$.</p><p>'
                            r'Donc $D_f = ]0, \sqrt{e}[ \cup ]\sqrt{e}, +\infty[$.',
        'piege': r'Écrire $u(x) \geq 0$ : $\ln 0$ n’existe pas, l’inégalité est stricte.',
        'sur_le_site': [q(1268, 'ln-2pc-haddar-ex11-b7'), q(1269, 'ln-2pc-haddar-ex7-b2'), q(1267, 'ln-2pc-haddar-ex12-b2')],
    },
    {
        'slug': '2pc-ln-equation', 'chapitre': LN,
        'type_question': 'Équation avec ln', 'technique': r'ln a = b ⟺ a = eᵇ',
        'titre': r'Résoudre $\ln(2 - x) = -3$',
        'resume': r'D’abord le domaine, puis $\ln A = b \iff A = e^b$.',
        'signaux': [r'Une équation $\ln(\ldots) = $ nombre, ou $\ln A = \ln B$.'],
        'pourquoi': r'$\ln$ et $\exp$ sont réciproques l’une de l’autre : $\ln A = b \iff A = e^b$. Le domaine élimine les '
                    r'valeurs qui ne conviennent pas.',
        'methode': [r'Écrire la condition d’existence ($A > 0$).',
                    r'Transformer : $\ln A = b \iff A = e^b$ ; $\ln A = \ln B \iff A = B$.',
                    'Résoudre, puis vérifier que la solution est dans le domaine.'],
        'exemple_enonce': r'Résoudre $\ln(3x + 1) = 2$.',
        'exemple_solution': r'Domaine : $x > -\dfrac{1}{3}$. $3x + 1 = e^2$, donc $x = \dfrac{e^2 - 1}{3}$, qui est bien $> -\dfrac{1}{3}$.</p><p>'
                            r'Donc $S = \left\{\dfrac{e^2 - 1}{3}\right\}$.',
        'piege': r'Écrire $\ln(3x + 1) = \ln 3x + \ln 1$ : $\ln$ d’une somme n’est pas la somme des $\ln$.',
        'sur_le_site': [q(1171, 'ln-application-2pc-ex3-b1-2'), q(1171, 'ln-application-2pc-ex3-b1-1'), q(1244, 'ds-synthese3-2pc-belkhatir-b9-1')],
    },
    {
        'slug': '2pc-ln-limites', 'chapitre': LN,
        'type_question': 'Limites avec ln', 'technique': 'Limites usuelles du logarithme',
        'titre': r'Calculer les limites de $f$ aux bornes de $D_f$ quand $f$ contient $\ln x$',
        'resume': r'Retiens $\dfrac{\ln x}{x} \to 0$ en $+\infty$, $x\ln x \to 0$ en $0^+$, $\dfrac{\ln x}{x - 1} \to 1$ en $1$.',
        'signaux': [r'Forme indéterminée avec $\ln x$ et $x$ (en $+\infty$ ou en $0^+$).'],
        'pourquoi': r'$x$ l’emporte sur $\ln x$ : en factorisant par $x$, il reste $\dfrac{\ln x}{x}$ qui tend vers $0$. '
                    r'En $0^+$, $x\ln x \to 0$ joue le même rôle.',
        'methode': ['Repérer la forme indéterminée.',
                    r'Factoriser pour faire apparaître $\dfrac{\ln x}{x}$ ou $x\ln x$.',
                    'Conclure avec les opérations sur les limites.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} (x - \ln x)$.',
        'exemple_solution': r'$x - \ln x = x\left(1 - \dfrac{\ln x}{x}\right)$ et $\dfrac{\ln x}{x} \to 0$.</p><p>Donc la limite vaut $+\infty$.',
        'piege': r'Écrire « $+\infty - \infty = 0$ » : c’est une forme indéterminée.',
        'sur_le_site': [q(1268, 'ln-2pc-haddar-ex11-b8'), q(1267, 'ln-2pc-haddar-ex12-b2'), q(1265, 'ln-2pc-haddar-ex10-b2-1')],
    },
    {
        'slug': '2pc-ln-derivee', 'chapitre': LN,
        'type_question': r'Dériver ln(u)', 'technique': r'(ln u)′ = u′/u',
        'titre': r'Calculer la dérivée de $\ln(u(x))$ et en déduire les variations',
        'resume': r'$(\ln u)’ = \dfrac{u’}{u}$ : comme $u > 0$, le signe est celui de $u’$.',
        'signaux': [r'« Calculer $f’(x)$ », $f$ contenant $\ln(u(x))$.'],
        'pourquoi': r'Sur le domaine, $u(x) > 0$ : le signe de $\dfrac{u’}{u}$ est celui de $u’$. Les variations de $\ln u$ '
                    r'sont donc celles de $u$.',
        'methode': [r'Identifier $u$ et calculer $u’$.', r'Écrire $(\ln u)’ = \dfrac{u’}{u}$ ; pour un produit $x\ln x$, dériver comme un produit.',
                    'Étudier le signe en utilisant $u > 0$.'],
        'exemple_enonce': r'Dériver $f(x) = \ln(x^2 + 1)$.',
        'exemple_solution': r'$f’(x) = \dfrac{2x}{x^2 + 1}$, du signe de $x$.</p><p>Donc $f$ est décroissante sur $]-\infty, 0]$ et croissante sur $[0, +\infty[$.',
        'piege': r'Écrire $(\ln u)’ = \dfrac{1}{u}$ : il manque $u’$.',
        'sur_le_site': [q(1269, 'ln-2pc-haddar-ex7-b4'), q(1266, 'ln-2pc-haddar-ex6-b7')],
    },

    # ───────────────────────────── Exponentielle
    {
        'slug': '2pc-exp-limites', 'chapitre': EX,
        'type_question': 'Limites avec l’exponentielle', 'technique': 'Limites usuelles de l’exponentielle',
        'titre': r'Calculer les limites de $f$ quand $f$ contient $e^x$',
        'resume': r'Retiens $\dfrac{e^x}{x} \to +\infty$ en $+\infty$, $xe^x \to 0$ en $-\infty$, $\dfrac{e^x - 1}{x} \to 1$ en $0$.',
        'signaux': [r'Forme indéterminée avec $e^x$ et une puissance de $x$.'],
        'pourquoi': r'L’exponentielle l’emporte sur les puissances : en factorisant par le terme le plus fort, on fait '
                    r'apparaître une limite usuelle.',
        'methode': [r'Repérer le terme dominant ($e^x$ en $+\infty$ ; en $-\infty$, $e^x \to 0$).',
                    r'Factoriser pour faire apparaître $\dfrac{e^x}{x}$, $xe^x$ ou $\dfrac{e^x - 1}{x}$.',
                    'Conclure avec les opérations sur les limites.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} (e^x - 2x)$.',
        'exemple_solution': r'$e^x - 2x = x\left(\dfrac{e^x}{x} - 2\right)$ et $\dfrac{e^x}{x} \to +\infty$.</p><p>Donc la limite vaut $+\infty$.',
        'piege': r'En $-\infty$, oublier que $e^x \to 0$ (et non $-\infty$).',
        'sur_le_site': [q(1257, 'exp-2pc-haddar-ex9-b2'), q(1256, 'exp-2pc-haddar-ex8-b3')],
    },
    {
        'slug': '2pc-exp-asymptote-oblique', 'chapitre': EX,
        'type_question': 'Asymptote oblique et position', 'technique': r'Signe de f(x) − (ax + b)',
        'titre': r'Montrer que $y = -x$ est asymptote oblique et étudier la position',
        'resume': r'$f(x) - (ax + b) \to 0$ : asymptote ; le signe de $f(x) - (ax + b)$ donne la position.',
        'signaux': [r'« Montrer que la droite $(\Delta) : y = ax + b$ est asymptote… puis déterminer la position relative ».'],
        'pourquoi': 'L’écart vertical entre la courbe et la droite tend vers $0$ : la courbe se rapproche de la droite. '
                    'Le même écart, positif ou négatif, dit si la courbe est au-dessus ou au-dessous.',
        'methode': [r'Calculer $f(x) - (ax + b)$ et le simplifier.',
                    r'Montrer qu’il tend vers $0$ en $+\infty$ (ou $-\infty$).',
                    'Étudier son signe pour la position relative.'],
        'exemple_enonce': r'$f(x) = x + 2 - e^{-x}$. Asymptote en $+\infty$ et position ?',
        'exemple_solution': r'$f(x) - (x + 2) = -e^{-x} \to 0$ : la droite $y = x + 2$ est asymptote en $+\infty$.</p><p>'
                            r'Et $-e^{-x} < 0$ : la courbe est au-dessous de la droite.',
        'piege': 'Étudier la position en un seul point : il faut le signe sur tout l’intervalle.',
        'sur_le_site': [q(1257, 'exp-2pc-haddar-ex9-b3-1'), q(1256, 'exp-2pc-haddar-ex8-b4-1'), q(1257, 'exp-2pc-haddar-ex9-b3-2')],
    },
    {
        'slug': '2pc-exp-domaine-quotient', 'chapitre': EX,
        'type_question': r'Domaine et calculs avec e^{2x}', 'technique': r'Poser X = e^x',
        'titre': r'Étudier $g(x) = \dfrac{e^{2x} - 1}{2e^x - 1}$',
        'resume': r'$e^{2x} = (e^x)^2$ : avec $X = e^x$, le domaine et les factorisations deviennent algébriques.',
        'signaux': [r'$e^{2x}$ et $e^x$ dans la même expression.'],
        'pourquoi': r'L’expression est une fraction rationnelle en $e^x$. On raisonne sur $X = e^x > 0$, puis on revient '
                    r'à $x$ avec $\ln$.',
        'methode': [r'Poser $X = e^x$ (avec $X > 0$).',
                    r'Domaine : $2X - 1 \neq 0$, soit $e^x \neq \dfrac{1}{2}$, soit $x \neq -\ln 2$.',
                    r'Factoriser en $X$ ($X^2 - 1 = (X - 1)(X + 1)$) pour les limites et les signes.'],
        'exemple_enonce': r'Résoudre $e^{2x} - 3e^x + 2 = 0$.',
        'exemple_solution': r'$X^2 - 3X + 2 = 0$ donne $X = 1$ ou $X = 2$.</p><p>Donc $x = 0$ ou $x = \ln 2$.',
        'piege': r'Oublier que $X = e^x > 0$ : une valeur négative de $X$ ne donne aucune solution.',
        'sur_le_site': [q(1252, 'exp-2pc-haddar-ex4-b2'), q(1252, 'exp-2pc-haddar-ex4-b4')],
    },

    # ───────────────────────────── Nombres complexes
    {
        'slug': '2pc-complexe-second-degre', 'chapitre': CX,
        'type_question': 'Équation du second degré dans ℂ', 'technique': 'Discriminant négatif',
        'titre': r'Résoudre $z^2 - 6z + 25 = 0$ dans $\mathbb{C}$',
        'resume': r'Si $\Delta < 0$ : $z = \dfrac{-b \pm i\sqrt{-\Delta}}{2a}$, deux solutions conjuguées.',
        'signaux': [r'« Résoudre dans l’ensemble $\mathbb{C}$ l’équation $az^2 + bz + c = 0$ » à coefficients réels.'],
        'pourquoi': r'Dans $\mathbb{C}$, $\Delta < 0$ s’écrit $\Delta = (i\sqrt{-\Delta})^2$ : la formule habituelle '
                    r'fonctionne avec ce nombre.',
        'methode': [r'Calculer $\Delta = b^2 - 4ac$.', r'Si $\Delta < 0$ : écrire $\Delta = (i\sqrt{-\Delta})^2$.',
                    r'Solutions : $z_1 = \dfrac{-b + i\sqrt{-\Delta}}{2a}$ et $z_2 = \overline{z_1}$.'],
        'exemple_enonce': r'Résoudre $z^2 - 4z + 13 = 0$.',
        'exemple_solution': r'$\Delta = 16 - 52 = -36 = (6i)^2$.</p><p>Donc $S = \{2 + 3i, 2 - 3i\}$.',
        'piege': r'Écrire $\sqrt{-36} = 6i$ : on écrit plutôt $-36 = (6i)^2$.',
        'sur_le_site': [q(1146, 'complexes-bac-2pc-ex6-b1'), q(1145, 'complexes-bac-2pc-ex5-b1'), q(1144, 'complexes-bac-2pc-ex4-b1')],
    },
    {
        'slug': '2pc-complexe-alignement-triangle', 'chapitre': CX,
        'type_question': 'Alignement, triangle rectangle', 'technique': r'Calculer (d − c)/(a − c)',
        'titre': r'Montrer que $A$, $C$, $D$ sont alignés, ou que $ABC$ est rectangle',
        'resume': r'$\dfrac{d - c}{a - c}$ réel : alignés ; imaginaire pur : angle droit en $C$.',
        'signaux': [r'« Calculer $\dfrac{d - c}{a - c}$ puis en déduire… », « montrer que $b - c = 2(a - c)$ ».'],
        'pourquoi': r'L’argument de $\dfrac{d - c}{a - c}$ est l’angle $(\overrightarrow{CA}, \overrightarrow{CD})$. Réel '
                    r'(angle $0$ ou $\pi$) : points alignés ; imaginaire pur (angle $\pm\dfrac{\pi}{2}$) : angle droit.',
        'methode': [r'Calculer le quotient sous forme algébrique (multiplier par le conjugué du dénominateur).',
                    r'Réel : $A$, $C$, $D$ alignés. Imaginaire pur : $(CA) \perp (CD)$. Module : rapport des longueurs $\dfrac{CD}{CA}$.'],
        'exemple_enonce': r'$a = 1 + i$, $c = 0$, $d = 3 + 3i$. Les points sont-ils alignés ?',
        'exemple_solution': r'$\dfrac{d - c}{a - c} = \dfrac{3 + 3i}{1 + i} = 3$, qui est réel.</p><p>Donc $A$, $C$, $D$ sont alignés.',
        'piege': r'Calculer $\dfrac{d}{a}$ au lieu de $\dfrac{d - c}{a - c}$ : on mesure l’angle en $O$, pas en $C$.',
        'sur_le_site': [q(1146, 'complexes-bac-2pc-ex6-b3'), q(1145, 'complexes-bac-2pc-ex5-b5'), q(1144, 'complexes-bac-2pc-ex4-b5')],
    },
    {
        'slug': '2pc-complexe-rotation', 'chapitre': CX,
        'type_question': 'Rotation en écriture complexe', 'technique': r'z′ − ω = e^{iθ}(z − ω)',
        'titre': r'Montrer que la rotation de centre $\Omega(1 + 2i)$ et d’angle $\dfrac{3\pi}{2}$ s’écrit $z’ = -iz - 1 + 3i$',
        'resume': r'Écris $z’ - \omega = e^{i\theta}(z - \omega)$, avec $e^{i\theta}$ calculé ($e^{i3\pi/2} = -i$).',
        'signaux': [r'« Montrer que $z’ = \ldots$ », « l’image du point $A$ par la rotation $R$ ».'],
        'pourquoi': r'Une rotation de centre $\Omega$ tourne le vecteur $\overrightarrow{\Omega M}$ : en complexes, on multiplie '
                    r'$z - \omega$ par $e^{i\theta}$. L’image d’un point se calcule ensuite en remplaçant $z$.',
        'methode': [r'Calculer $e^{i\theta}$ ($e^{i\pi/2} = i$, $e^{i\pi} = -1$, $e^{i3\pi/2} = -i$…).',
                    r'Écrire $z’ = \omega + e^{i\theta}(z - \omega)$ et développer.',
                    r'Image de $A$ : remplacer $z$ par $a$.'],
        'exemple_enonce': r'Écriture de la rotation de centre $\Omega(i)$ et d’angle $\dfrac{\pi}{2}$.',
        'exemple_solution': r'$z’ - i = i(z - i)$.</p><p>Donc $z’ = iz + 1 + i$.',
        'piege': r'Oublier de développer $e^{i\theta} \times (-\omega)$ : le terme constant est faux.',
        'sur_le_site': [q(1145, 'complexes-bac-2pc-ex5-b3'), q(1145, 'complexes-bac-2pc-ex5-b4')],
    },
    {
        'slug': '2pc-complexe-forme-trigo', 'chapitre': CX,
        'type_question': 'Forme trigonométrique', 'technique': 'Module, puis cosinus et sinus',
        'titre': r'Écrire $\dfrac{d - p}{a - p}$ sous forme trigonométrique et en déduire un angle',
        'resume': r'Calcule le module $r$, puis reconnais $\cos\theta = \dfrac{x}{r}$ et $\sin\theta = \dfrac{y}{r}$.',
        'signaux': [r'« Écrire sous forme trigonométrique », « en déduire une mesure de l’angle $(\overrightarrow{PA}, \overrightarrow{PD})$ ».'],
        'pourquoi': r'$z = r(\cos\theta + i\sin\theta)$ : en divisant par $r$, on obtient le cosinus et le sinus d’un angle '
                    r'connu. L’argument d’un quotient $\dfrac{d - p}{a - p}$ est un angle orienté.',
        'methode': [r'Mettre $z$ sous forme algébrique $x + iy$.',
                    r'Calculer $r = \sqrt{x^2 + y^2}$, puis $\dfrac{x}{r}$ et $\dfrac{y}{r}$.',
                    r'Reconnaître l’angle ($\dfrac{\sqrt{2}}{2}$, $\dfrac{1}{2}$, $\dfrac{\sqrt{3}}{2}$…) et écrire $z = r(\cos\theta + i\sin\theta)$.'],
        'exemple_enonce': r'Écrire $z = 1 + i\sqrt{3}$ sous forme trigonométrique.',
        'exemple_solution': r'$|z| = \sqrt{1 + 3} = 2$, $\cos\theta = \dfrac{1}{2}$, $\sin\theta = \dfrac{\sqrt{3}}{2}$, donc $\theta = \dfrac{\pi}{3}$.</p><p>'
                            r'Donc $z = 2\left(\cos\dfrac{\pi}{3} + i\sin\dfrac{\pi}{3}\right)$.',
        'piege': r'Écrire $-2\left(\cos\theta + i\sin\theta\right)$ : le module est positif.',
        'sur_le_site': [q(1146, 'complexes-bac-2pc-ex6-b5'), q(1143, 'complexes-bac-2pc-ex3-b2-1'), q(1143, 'complexes-bac-2pc-ex3-b2-2')],
    },
]
