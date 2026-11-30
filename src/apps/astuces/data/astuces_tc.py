"""Astuces du Tronc commun Sciences — les 7 chapitres qui ont des exercices et des devoirs sur le site (30/11/2026).
Choisies à partir des questions du site (énoncés, solutions et théorèmes cités, relus chapitre par chapitre) : les
techniques les plus demandées en DS, puis celles qu'un élève ne trouve pas seul.

Même format que astuces_2sm.py ; `sur_le_site` renvoie aux questions par numéro de contenu et id de bloc.
Charger : python manage.py charger_astuces
"""
NIVEAU = 'Tronc commun Sciences'

EN = 'Ensembles de nombres ℕ, ℤ, 𝔻, ℚ et ℝ'
AR = 'Arithmétique dans ℕ'
VE = 'Calcul vectoriel dans le plan'
OR = 'Ordre dans ℝ'
PO = 'Polynômes'
EQ = 'Équations, inéquations et systèmes'
TR = 'Calcul trigonométrique'


def q(contenu, bloc, note=''):
    r = {'id': contenu, 'bloc': bloc}
    if note:
        r['note'] = note
    return r


ASTUCES = [
    # ───────────────────────────── Ensembles de nombres
    {
        'slug': 'tc-expression-conjuguee', 'chapitre': EN,
        'type_question': 'Simplifier un quotient avec des racines', 'technique': 'Expression conjuguée',
        'titre': r'Enlever la racine carrée d’un dénominateur',
        'resume': r'Multiplie par l’expression conjuguée : $(\sqrt{a} - \sqrt{b})(\sqrt{a} + \sqrt{b}) = a - b$.',
        'signaux': [r'Un dénominateur de la forme $\sqrt{a} + \sqrt{b}$, $\sqrt{a} - 1$, $2 + \sqrt{3}$…',
                    r'« Montrer que $\dfrac{1}{x} = \sqrt{3} - \sqrt{2}$ », « montrer que $A$ est un entier ».'],
        'pourquoi': r'L’identité $(u - v)(u + v) = u^2 - v^2$ fait disparaître les racines : $(\sqrt{a})^2 = a$. '
                    r'Le dénominateur devient un nombre entier, et le calcul se termine.',
        'methode': [r'Repérer le dénominateur $u + v$ (ou $u - v$).',
                    r'Multiplier le numérateur ET le dénominateur par $u - v$ (ou $u + v$).',
                    r'Développer le dénominateur avec $(u - v)(u + v) = u^2 - v^2$, puis simplifier.'],
        'exemple_enonce': r'Écrire $\dfrac{4}{\sqrt{5} - 1}$ sans racine au dénominateur.',
        'exemple_solution': r'$\dfrac{4}{\sqrt{5} - 1} = \dfrac{4(\sqrt{5} + 1)}{(\sqrt{5} - 1)(\sqrt{5} + 1)} = '
                            r'\dfrac{4(\sqrt{5} + 1)}{5 - 1}$.</p><p>Donc $\dfrac{4}{\sqrt{5} - 1} = \sqrt{5} + 1$.',
        'piege': r'Multiplier seulement le dénominateur : la fraction change de valeur.',
        'sur_le_site': [q(1030, 'ensembles-tc-fidni-ex15-b3'), q(1026, 'ensembles-tc-fidni-ex11-b2'),
                        q(1026, 'ensembles-tc-fidni-ex11-b3', 'somme qui se simplifie terme à terme')],
    },
    {
        'slug': 'tc-decimal-denominateur', 'chapitre': EN,
        'type_question': 'Le nombre est-il décimal ?', 'technique': 'Fraction irréductible',
        'titre': r'Reconnaître un nombre décimal',
        'resume': r'Fraction irréductible dont le dénominateur n’a que des $2$ et des $5$ : décimal.',
        'signaux': [r'« Dire si le nombre est décimal », « montrer que $x \in \mathbb{D}$ ».'],
        'pourquoi': r'Un décimal s’écrit $\dfrac{a}{10^n}$ et $10^n = 2^n \times 5^n$. Une fraction irréductible est '
                    r'décimale exactement quand son dénominateur ne contient que les facteurs premiers $2$ et $5$.',
        'methode': ['Rendre la fraction irréductible (décomposer numérateur et dénominateur).',
                    'Décomposer le dénominateur en facteurs premiers.',
                    r'Seulement des $2$ et des $5$ : décimal (compléter pour obtenir $10^n$). Un autre facteur premier '
                    r'($3$, $7$…) : pas décimal.'],
        'exemple_enonce': r'$\dfrac{27}{120}$ est-il décimal ?',
        'exemple_solution': r'$\dfrac{27}{120} = \dfrac{9}{40}$ (on simplifie par $3$) et $40 = 2^3 \times 5$.</p><p>'
                            r'$\dfrac{9}{40} = \dfrac{9 \times 25}{40 \times 25} = \dfrac{225}{1000} = 0{,}225$.</p><p>'
                            r'Donc $\dfrac{27}{120}$ est décimal.',
        'piege': r'Regarder le dénominateur avant de simplifier : $\dfrac{3}{6}$ a un $3$ au dénominateur mais vaut $0{,}5$.',
        'sur_le_site': [q(1023, 'ensembles-tc-fidni-ex08-b1-1'), q(1023, 'ensembles-tc-fidni-ex08-b1-3')],
    },
    {
        'slug': 'tc-racine-carre-parfait', 'chapitre': EN,
        'type_question': 'Simplifier des racines carrées', 'technique': 'Carrés parfaits',
        'titre': r'Simplifier $\sqrt{50}$, $\sqrt{12}$… pour additionner des racines',
        'resume': r'Sors le plus grand carré parfait : $\sqrt{50} = \sqrt{25 \times 2} = 5\sqrt{2}$.',
        'signaux': [r'Une somme de racines différentes : $\sqrt{50} + \sqrt{18} - 3\sqrt{8}$.'],
        'pourquoi': r'On ne peut additionner que des racines identiques ($2\sqrt{2} + 3\sqrt{2} = 5\sqrt{2}$). '
                    r'En sortant les carrés parfaits, toutes les racines deviennent la même.',
        'methode': [r'Écrire chaque nombre sous la racine comme (carré parfait) $\times$ (petit nombre).',
                    r'Utiliser $\sqrt{a^2 b} = a\sqrt{b}$ pour $a \geq 0$.', 'Regrouper les racines identiques.'],
        'exemple_enonce': r'Simplifier $A = \sqrt{48} - 2\sqrt{27} + \sqrt{75}$.',
        'exemple_solution': r'$\sqrt{48} = 4\sqrt{3}$, $\sqrt{27} = 3\sqrt{3}$, $\sqrt{75} = 5\sqrt{3}$.</p><p>'
                            r'$A = 4\sqrt{3} - 6\sqrt{3} + 5\sqrt{3}$.</p><p>Donc $A = 3\sqrt{3}$.',
        'piege': r'Écrire $\sqrt{a + b} = \sqrt{a} + \sqrt{b}$ : c’est faux ($\sqrt{9 + 16} = 5$, pas $7$).',
        'sur_le_site': [q(1027, 'ensembles-tc-fidni-ex12-b1-1'), q(1027, 'ensembles-tc-fidni-ex12-b1-2')],
    },
    {
        'slug': 'tc-racine-emboitee', 'chapitre': EN,
        'type_question': 'Simplifier une racine emboîtée', 'technique': 'Reconnaître un carré',
        'titre': r'Simplifier $\sqrt{7 + 4\sqrt{3}}$',
        'resume': r'Cherche un carré $(a + b\sqrt{3})^2$ égal au nombre sous la racine.',
        'signaux': [r'Une racine qui contient une autre racine : $\sqrt{a + b\sqrt{c}}$.',
                    r'Une question avant fait calculer $(2 + \sqrt{3})^2$.'],
        'pourquoi': r'$(a + b\sqrt{c})^2 = a^2 + cb^2 + 2ab\sqrt{c}$ a exactement cette forme. Si le nombre sous la racine '
                    r'est un carré $u^2$, alors $\sqrt{u^2} = |u|$, et la racine disparaît.',
        'methode': [r'Développer le carré proposé (ou chercher $a$ et $b$ avec $2ab\sqrt{c}$ = le terme en racine).',
                    r'Constater que le nombre sous la racine vaut $u^2$.',
                    r'Conclure $\sqrt{u^2} = |u|$ : vérifier le signe de $u$.'],
        'exemple_enonce': r'Simplifier $\sqrt{11 - 6\sqrt{2}}$.',
        'exemple_solution': r'$(3 - \sqrt{2})^2 = 9 - 6\sqrt{2} + 2 = 11 - 6\sqrt{2}$.</p><p>'
                            r'Et $3 - \sqrt{2} > 0$, donc $\sqrt{11 - 6\sqrt{2}} = 3 - \sqrt{2}$.',
        'piege': r'Oublier la valeur absolue : $\sqrt{(1 - \sqrt{2})^2} = \sqrt{2} - 1$, pas $1 - \sqrt{2}$.',
        'sur_le_site': [q(1020, 'ensembles-tc-fidni-ex05-b2'), q(1020, 'ensembles-tc-fidni-ex05-b3-1')],
    },

    # ───────────────────────────── Arithmétique dans ℕ
    {
        'slug': 'tc-parite-expression', 'chapitre': AR,
        'type_question': 'Parité d’une expression en n', 'technique': 'Factoriser, produit de consécutifs',
        'titre': r'Étudier la parité de $n^2 + 5n + 2026$',
        'resume': r'Fais apparaître $n(n + 1)$ : deux entiers consécutifs, l’un est pair.',
        'signaux': [r'« Étudier la parité de… » avec un $n^2$.',
                    r'Une expression où on peut écrire $n^2 + n = n(n + 1)$.'],
        'pourquoi': r'$n$ et $n + 1$ sont consécutifs : l’un des deux est pair, donc leur produit est pair. Cela évite '
                    r'de séparer « $n$ pair » et « $n$ impair ».',
        'methode': [r'Isoler $n^2 + n$ (ou $n^2 + 3n = n^2 + n + 2n$…).',
                    r'Écrire $n^2 + n = n(n + 1)$ : pair.',
                    r'Le reste est un multiple de $2$, ou $2k + 1$ : conclure avec « pair + pair = pair », '
                    r'« pair + impair = impair ».'],
        'exemple_enonce': r'Étudier la parité de $A = n^2 + 7n + 1$.',
        'exemple_solution': r'$A = n^2 + n + 6n + 1 = n(n + 1) + 2(3n) + 1$.</p><p>$n(n + 1)$ est pair (deux entiers '
                            r'consécutifs) et $2(3n)$ est pair, donc $n(n + 1) + 2(3n)$ est pair.</p><p>Donc $A$ est impair.',
        'piege': r'Essayer avec $n = 1$ et $n = 2$ seulement : deux exemples ne démontrent rien.',
        'sur_le_site': [q(294, 'ds1-tcs-2026-haddar-b3-2'), q(298, 'ds1-tcs-2025-hafaoui-b8'), q(255, 'ds1-tcs-2026-b8')],
    },
    {
        'slug': 'tc-pgcd-ppcm-decomposition', 'chapitre': AR,
        'type_question': 'PGCD, PPCM, fraction irréductible', 'technique': 'Décomposition en facteurs premiers',
        'titre': 'Trouver le PGCD et le PPCM sans chercher tous les diviseurs',
        'resume': r'PGCD : facteurs communs au plus petit exposant ; PPCM : tous les facteurs au plus grand exposant.',
        'signaux': [r'« Décomposer $a$ et $b$ en produit de facteurs premiers » suivi de « en déduire le PGCD ».',
                    r'« Simplifier $\dfrac{a}{b}$ », « rendre irréductible ».'],
        'pourquoi': r'Un diviseur commun ne peut contenir que des facteurs premiers communs, au plus autant de fois '
                    r'que dans chacun : d’où le plus petit exposant. Pour le PPCM, il faut tout contenir : plus grand exposant.',
        'methode': [r'Décomposer : diviser par $2$, $3$, $5$, $7$… tant que c’est possible.',
                    'PGCD : produit des facteurs communs, chacun au plus petit exposant.',
                    'PPCM : produit de tous les facteurs, chacun au plus grand exposant.',
                    r'Fraction irréductible : diviser numérateur et dénominateur par le PGCD.'],
        'exemple_enonce': r'$a = 180$ et $b = 168$. Calculer $\operatorname{PGCD}(a, b)$ et simplifier $\dfrac{a}{b}$.',
        'exemple_solution': r'$180 = 2^2 \times 3^2 \times 5$ et $168 = 2^3 \times 3 \times 7$.</p><p>'
                            r'$\operatorname{PGCD} = 2^2 \times 3 = 12$, $\operatorname{PPCM} = 2^3 \times 3^2 \times 5 \times 7 = 2520$.</p><p>'
                            r'Donc $\dfrac{180}{168} = \dfrac{15}{14}$.',
        'piege': 'Prendre le plus grand exposant pour le PGCD : on obtient un nombre qui ne divise plus les deux.',
        'sur_le_site': [q(294, 'ds1-tcs-2026-haddar-b8-1'), q(298, 'ds1-tcs-2025-hafaoui-b4'), q(298, 'ds1-tcs-2025-hafaoui-b5')],
    },
    {
        'slug': 'tc-quotient-entier', 'chapitre': AR,
        'type_question': r'Trouver n pour que (n + a)/(n + b) soit entier', 'technique': 'Faire apparaître un diviseur',
        'titre': r'Trouver les $n$ tels que $\dfrac{n + 17}{n + 3}$ soit un entier',
        'resume': r'Écris $\dfrac{n + 17}{n + 3} = 1 + \dfrac{14}{n + 3}$ : $n + 3$ doit diviser $14$.',
        'signaux': [r'« Déterminer les entiers naturels $n$ tels que $\dfrac{n + a}{n + b} \in \mathbb{N}$ ».'],
        'pourquoi': r'Le $n$ du numérateur et celui du dénominateur se compensent : il reste $1 + \dfrac{k}{n + b}$ avec $k$ '
                    r'fixe. Le problème devient : trouver les diviseurs de $k$, une liste finie.',
        'methode': [r'Écrire $n + a = (n + b) + (a - b)$, donc $\dfrac{n + a}{n + b} = 1 + \dfrac{a - b}{n + b}$.',
                    r'Le nombre est entier si et seulement si $n + b$ divise $a - b$.',
                    r'Lister les diviseurs de $a - b$ qui sont $\geq b$, puis retrouver $n$.'],
        'exemple_enonce': r'Trouver les entiers naturels $n$ tels que $\dfrac{n + 9}{n + 1} \in \mathbb{N}$.',
        'exemple_solution': r'$\dfrac{n + 9}{n + 1} = 1 + \dfrac{8}{n + 1}$ : il faut que $n + 1$ divise $8$.</p><p>'
                            r'$n + 1 \in \{1, 2, 4, 8\}$, donc $n \in \{0, 1, 3, 7\}$.',
        'piege': r'Oublier le diviseur $1$ (ici $n = 0$) ou garder des $n$ négatifs.',
        'sur_le_site': [q(298, 'ds1-tcs-2025-hafaoui-b13'), q(255, 'ds1-tcs-2026-b13')],
    },
    {
        'slug': 'tc-produit-egal-constante', 'chapitre': AR,
        'type_question': 'Couples d’entiers solutions', 'technique': 'Factoriser en produit = constante',
        'titre': r'Trouver les couples $(x, y)$ tels que $xy - 2y + 3x = 18$',
        'resume': r'Factorise en $(x + \ldots)(y + \ldots) = $ nombre, puis liste les diviseurs.',
        'signaux': [r'Une équation en $x$ et $y$ entiers avec un terme $xy$.',
                    r'La question d’avant fait vérifier une factorisation.'],
        'pourquoi': r'Un produit de deux entiers égal à un nombre fixe : chaque facteur est un diviseur de ce nombre. '
                    r'On passe d’une infinité de possibilités à une petite liste.',
        'methode': [r'Factoriser : $xy - 2y + 3x = (x - 2)(y + 3) + 6$.',
                    r'Se ramener à $(x - 2)(y + 3) = 12$.',
                    r'Écrire $12$ comme produit $d \times d’$ de deux entiers, puis $x = d + 2$, $y = d’ - 3$ (garder $x, y \geq 0$).'],
        'exemple_enonce': r'Trouver les entiers naturels $x, y$ tels que $xy + x + y = 5$.',
        'exemple_solution': r'$xy + x + y + 1 = 6$, soit $(x + 1)(y + 1) = 6$.</p><p>'
                            r'$(x + 1, y + 1) \in \{(1, 6), (2, 3), (3, 2), (6, 1)\}$.</p><p>'
                            r'Donc $(x, y) \in \{(0, 5), (1, 2), (2, 1), (5, 0)\}$.',
        'piege': r'Oublier l’ordre des facteurs : $(2, 3)$ et $(3, 2)$ donnent deux couples différents.',
        'sur_le_site': [q(294, 'ds1-tcs-2026-haddar-b12')],
    },

    # ───────────────────────────── Calcul vectoriel
    {
        'slug': 'tc-exprimer-vecteur-base', 'chapitre': VE,
        'type_question': 'Exprimer un vecteur', 'technique': 'Relation de Chasles',
        'titre': r'Écrire $\overrightarrow{AG}$ en fonction de $\overrightarrow{AB}$ et $\overrightarrow{AC}$',
        'resume': r'Passe par $A$ avec Chasles, puis remplace chaque vecteur par sa définition.',
        'signaux': [r'« Exprimer… en fonction de $\overrightarrow{AB}$ et $\overrightarrow{AC}$ ».',
                    r'Un point défini par une égalité : $\overrightarrow{BE} = \frac{1}{2}\overrightarrow{AB}$.'],
        'pourquoi': r'Tous les calculs deviennent faciles dans une même « base » $(\overrightarrow{AB}, \overrightarrow{AC})$ : '
                    r'pour comparer deux vecteurs, il suffit de comparer leurs coefficients.',
        'methode': [r'Chasles en passant par $A$ : $\overrightarrow{XY} = \overrightarrow{XA} + \overrightarrow{AY}$.',
                    'Remplacer chaque morceau par l’égalité de l’énoncé.',
                    r'Regrouper : $\alpha\overrightarrow{AB} + \beta\overrightarrow{AC}$.'],
        'exemple_enonce': r'$E$ vérifie $\overrightarrow{BE} = 2\overrightarrow{BC}$. Exprimer $\overrightarrow{AE}$ en fonction '
                          r'de $\overrightarrow{AB}$ et $\overrightarrow{AC}$.',
        'exemple_solution': r'$\overrightarrow{AE} = \overrightarrow{AB} + \overrightarrow{BE} = \overrightarrow{AB} + '
                            r'2(\overrightarrow{BA} + \overrightarrow{AC})$.</p><p>'
                            r'Donc $\overrightarrow{AE} = -\overrightarrow{AB} + 2\overrightarrow{AC}$.',
        'piege': r'Écrire $\overrightarrow{BC} = \overrightarrow{AC} + \overrightarrow{AB}$ : c’est $\overrightarrow{BA} + \overrightarrow{AC}$.',
        'sur_le_site': [q(1339, 'vecteurs-tcf-haddar-ex9-b2'), q(1337, 'vecteurs-tcf-haddar-ex7-b3'),
                        q(1335, 'vecteurs-tcf-haddar-ex5-b4')],
    },
    {
        'slug': 'tc-alignement-colinearite', 'chapitre': VE,
        'type_question': 'Montrer que trois points sont alignés', 'technique': 'Colinéarité',
        'titre': r'Montrer que $E$, $C$ et $F$ sont alignés',
        'resume': r'Trouve un réel $k$ avec $\overrightarrow{CF} = k\overrightarrow{CE}$.',
        'signaux': [r'« Montrer que les points… sont alignés », souvent après « exprimer… en fonction de… ».'],
        'pourquoi': r'Deux vecteurs colinéaires qui partent du même point portent la même droite : les trois points '
                    r'sont dessus. La colinéarité se lit sur les coefficients dans la même base.',
        'methode': [r'Exprimer deux vecteurs avec un point commun ($\overrightarrow{CE}$, $\overrightarrow{CF}$) dans la même base.',
                    r'Comparer les coefficients : trouver $k$ tel que $\overrightarrow{CF} = k\overrightarrow{CE}$.',
                    'Conclure : vecteurs colinéaires avec un point commun, donc points alignés.'],
        'exemple_enonce': r'$\overrightarrow{CE} = \overrightarrow{AB} - 2\overrightarrow{AC}$ et '
                          r'$\overrightarrow{CF} = -3\overrightarrow{AB} + 6\overrightarrow{AC}$. $C$, $E$, $F$ sont-ils alignés ?',
        'exemple_solution': r'$-3\overrightarrow{CE} = -3\overrightarrow{AB} + 6\overrightarrow{AC} = \overrightarrow{CF}$.</p><p>'
                            r'Donc $\overrightarrow{CF}$ et $\overrightarrow{CE}$ sont colinéaires, avec $C$ en commun : $C$, $E$, $F$ sont alignés.',
        'piege': r'Prendre deux vecteurs sans point commun ($\overrightarrow{AB}$ et $\overrightarrow{CD}$) : on montre un parallélisme, pas un alignement.',
        'sur_le_site': [q(1338, 'vecteurs-tcf-haddar-ex8-b3'), q(1339, 'vecteurs-tcf-haddar-ex9-b5'),
                        q(1336, 'vecteurs-tcf-haddar-ex6-b3')],
    },
    {
        'slug': 'tc-parallelogramme-vecteurs', 'chapitre': VE,
        'type_question': 'Nature d’un quadrilatère', 'technique': 'Égalité de vecteurs',
        'titre': r'Montrer que $ABCD$ est un parallélogramme',
        'resume': r'Montre $\overrightarrow{AB} = \overrightarrow{DC}$ (attention à l’ordre des lettres).',
        'signaux': [r'« En déduire la nature de $AOGD$ », « montrer que $IJCE$ est un parallélogramme ».'],
        'pourquoi': r'$\overrightarrow{AB} = \overrightarrow{DC}$ dit que $[AB]$ et $[DC]$ sont parallèles, de même longueur '
                    r'et dans le même sens : c’est la définition vectorielle du parallélogramme $ABCD$.',
        'methode': [r'Choisir deux côtés opposés dans l’ordre du nom : pour $ABCD$, $\overrightarrow{AB}$ et $\overrightarrow{DC}$.',
                    'Les exprimer dans la même base et vérifier qu’ils sont égaux.',
                    r'Ajouter que les points ne sont pas alignés (sinon le « parallélogramme » est aplati).'],
        'exemple_enonce': r'$\overrightarrow{AI} = \frac{1}{2}\overrightarrow{AB}$ et $\overrightarrow{CJ} = \frac{1}{2}\overrightarrow{CD}$ '
                          r'dans le parallélogramme $ABCD$. Montrer que $AICJ$ est un parallélogramme.',
        'exemple_solution': r'$\overrightarrow{JC} = -\frac{1}{2}\overrightarrow{CD} = \frac{1}{2}\overrightarrow{DC} = '
                            r'\frac{1}{2}\overrightarrow{AB} = \overrightarrow{AI}$.</p><p>'
                            r'Donc $\overrightarrow{AI} = \overrightarrow{JC}$ : $AICJ$ est un parallélogramme.',
        'piege': r'Écrire $\overrightarrow{AB} = \overrightarrow{CD}$ : cela donne le parallélogramme $ABDC$, pas $ABCD$.',
        'sur_le_site': [q(1339, 'vecteurs-tcf-haddar-ex9-b3')],
    },
    {
        'slug': 'tc-milieu-vecteurs', 'chapitre': VE,
        'type_question': 'Montrer qu’un point est un milieu', 'technique': 'Caractérisation du milieu',
        'titre': r'Montrer que $C$ est le milieu de $[IJ]$',
        'resume': r'Montre $\overrightarrow{CI} + \overrightarrow{CJ} = \vec{0}$, ou $\overrightarrow{IC} = \overrightarrow{CJ}$.',
        'signaux': [r'« Montrer que … est le milieu de … ».'],
        'pourquoi': r'$C$ milieu de $[IJ]$ $\iff$ $\overrightarrow{IC} = \overrightarrow{CJ}$ : même direction, même sens, '
                    r'même longueur. Une seule égalité vectorielle suffit.',
        'methode': [r'Exprimer $\overrightarrow{CI}$ et $\overrightarrow{CJ}$ dans la même base.',
                    r'Vérifier que leur somme est nulle (ou que $\overrightarrow{IC} = \overrightarrow{CJ}$).',
                    'Conclure.'],
        'exemple_enonce': r'$\overrightarrow{CI} = \overrightarrow{AB} - \overrightarrow{AC}$ et '
                          r'$\overrightarrow{CJ} = \overrightarrow{AC} - \overrightarrow{AB}$. Montrer que $C$ est le milieu de $[IJ]$.',
        'exemple_solution': r'$\overrightarrow{CI} + \overrightarrow{CJ} = \vec{0}$.</p><p>Donc $C$ est le milieu de $[IJ]$.',
        'piege': r'Montrer seulement $CI = CJ$ (longueurs) : $C$ peut être sur la médiatrice sans être le milieu.',
        'sur_le_site': [q(1338, 'vecteurs-tcf-haddar-ex8-b4-1')],
    },

    # ───────────────────────────── Ordre dans ℝ
    {
        'slug': 'tc-comparer-difference', 'chapitre': OR,
        'type_question': 'Comparer deux nombres', 'technique': 'Signe de la différence',
        'titre': r'Comparer $a = \dfrac{n + 2}{n + 3}$ et $b = \dfrac{n + 1}{n + 2}$',
        'resume': r'Calcule $a - b$ et cherche son signe.',
        'signaux': [r'« Comparer $a$ et $b$ » quand $a$ et $b$ sont des fractions ou des expressions en $x$, $n$.'],
        'pourquoi': r'$a \leq b \iff a - b \leq 0$. Une différence se met au même dénominateur, se factorise, et son '
                    r'signe se lit facilement.',
        'methode': [r'Calculer $a - b$ et réduire au même dénominateur.',
                    'Factoriser le numérateur si possible.',
                    'Étudier le signe de chaque facteur, puis conclure.'],
        'exemple_enonce': r'Pour $x > 0$, comparer $\dfrac{x}{x + 1}$ et $\dfrac{x + 1}{x + 2}$.',
        'exemple_solution': r'$\dfrac{x}{x + 1} - \dfrac{x + 1}{x + 2} = \dfrac{x(x + 2) - (x + 1)^2}{(x + 1)(x + 2)} = '
                            r'\dfrac{-1}{(x + 1)(x + 2)} < 0$.</p><p>Donc $\dfrac{x}{x + 1} < \dfrac{x + 1}{x + 2}$.',
        'piege': 'Comparer avec quelques valeurs à la calculatrice : ce n’est pas une démonstration.',
        'sur_le_site': [q(1349, 'cc2-tcs-katiba-2026-b5'), q(600, 'ordre-tcs-rev-ex24-b2')],
    },
    {
        'slug': 'tc-comparer-carres', 'chapitre': OR,
        'type_question': 'Comparer deux nombres avec des racines', 'technique': 'Comparer les carrés',
        'titre': r'Comparer $2\sqrt{5}$ et $3\sqrt{2}$',
        'resume': r'Deux nombres positifs sont rangés comme leurs carrés.',
        'signaux': [r'Deux nombres positifs avec des racines carrées.'],
        'pourquoi': r'Sur $[0, +\infty[$, la fonction carré est croissante : $0 \leq a \leq b \iff a^2 \leq b^2$. Le carré '
                    r'fait disparaître les racines.',
        'methode': ['Vérifier que les deux nombres sont positifs.',
                    'Calculer les deux carrés (identités remarquables si besoin).',
                    'Comparer les carrés ; s’ils contiennent encore une racine, recommencer.'],
        'exemple_enonce': r'Comparer $\sqrt{3} + \sqrt{5}$ et $\sqrt{15}$.',
        'exemple_solution': r'$(\sqrt{3} + \sqrt{5})^2 = 8 + 2\sqrt{15}$ et $(\sqrt{15})^2 = 15$.</p><p>'
                            r'Comparer $8 + 2\sqrt{15}$ et $15$ revient à comparer $2\sqrt{15}$ et $7$ : '
                            r'$(2\sqrt{15})^2 = 60 > 49 = 7^2$, donc $2\sqrt{15} > 7$.</p><p>'
                            r'Alors $(\sqrt{3} + \sqrt{5})^2 > 15$. Donc $\sqrt{3} + \sqrt{5} > \sqrt{15}$.',
        'piege': r'Élever au carré des nombres de signes différents : $-3 < 2$ mais $9 > 4$.',
        'sur_le_site': [q(595, 'ordre-tcs-rev-ex17-b1'), q(1348, 'ds2-tcs-fidni-2026-preparation-b3')],
    },
    {
        'slug': 'tc-encadrer-expression', 'chapitre': OR,
        'type_question': 'Encadrer une expression', 'technique': 'Opérations sur les encadrements',
        'titre': 'Encadrer une somme, un produit, un quotient',
        'resume': 'On additionne des encadrements ; on ne les soustrait jamais : on ajoute l’opposé.',
        'signaux': [r'« Sachant que $1 < x < 2$, donner un encadrement de $A$ ».'],
        'pourquoi': r'Les règles d’ordre ne marchent que pour additionner, et multiplier des nombres POSITIFS. '
                    r'Pour soustraire, on encadre l’opposé ; pour diviser, on encadre l’inverse.',
        'methode': [r'Encadrer chaque morceau ($x^2$, $-3x$, $\dfrac{1}{x}$…) à partir de l’encadrement de $x$.',
                    r'Opposé : $a < x < b \Rightarrow -b < -x < -a$. Inverse (nombres positifs) : $\dfrac{1}{b} < \dfrac{1}{x} < \dfrac{1}{a}$.',
                    'Additionner les encadrements morceau par morceau.'],
        'exemple_enonce': r'Pour $2 < x < 3$, encadrer $A = x - \dfrac{1}{x}$.',
        'exemple_solution': r'$\dfrac{1}{3} < \dfrac{1}{x} < \dfrac{1}{2}$, donc $-\dfrac{1}{2} < -\dfrac{1}{x} < -\dfrac{1}{3}$.</p><p>'
                            r'On additionne avec $2 < x < 3$ : $\dfrac{3}{2} < A < \dfrac{8}{3}$.',
        'piege': r'Soustraire les bornes : de $2 < x < 3$ et $1 < y < 2$, on n’obtient PAS $1 < x - y < 1$.',
        'sur_le_site': [q(1349, 'cc2-tcs-katiba-2026-b22'), q(613, 'ordre-tcs-ex11-b2'), q(1349, 'cc2-tcs-katiba-2026-b24')],
    },
    {
        'slug': 'tc-valeur-absolue-distance', 'chapitre': OR,
        'type_question': 'Inéquation avec une valeur absolue', 'technique': 'Distance sur la droite',
        'titre': r'Résoudre $|x - 2| < 5$ sans calcul',
        'resume': r'$|x - a| \leq r \iff a - r \leq x \leq a + r$ : la distance de $x$ à $a$.',
        'signaux': [r'$|x - a|$ comparé à un nombre positif.'],
        'pourquoi': r'$|x - a|$ est la distance entre $x$ et $a$. « Distance au plus $r$ » donne un intervalle centré en $a$, '
                    r'de rayon $r$.',
        'methode': [r'Mettre sous la forme $|x - a|$ ($|2 - x| = |x - 2|$, $|2x - 6| = 2|x - 3|$).',
                    r'$|x - a| \leq r$ : $x \in [a - r, a + r]$. $|x - a| \geq r$ : $x$ hors de cet intervalle.',
                    r'Si $r < 0$ : $|x - a| \leq r$ n’a aucune solution.'],
        'exemple_enonce': r'Résoudre $|2x + 1| \leq 3$.',
        'exemple_solution': r'$-3 \leq 2x + 1 \leq 3$, soit $-4 \leq 2x \leq 2$.</p><p>Donc $S = [-2, 1]$.',
        'piege': r'$|x - 1| < -2$ : pas de calcul, aucune solution (une valeur absolue est positive).',
        'sur_le_site': [q(588, 'ordre-tcs-rev-ex9-b2-1'), q(588, 'ordre-tcs-rev-ex9-b2-3'), q(477, 'ordre-tcs-ex29-b4')],
    },
    {
        'slug': 'tc-valeur-approchee', 'chapitre': OR,
        'type_question': 'Valeur approchée à une précision donnée', 'technique': 'Majorer l’écart',
        'titre': r'Donner une valeur approchée de $\dfrac{1}{\sqrt{4{,}16}}$ à $10^{-2}$ près',
        'resume': r'Une question précédente majore $|A - a|$ : choisis $x$ pour retrouver le nombre demandé.',
        'signaux': [r'« En déduire que $|A - a| \leq \ldots$ » puis « en déduire une valeur approchée de… ».'],
        'pourquoi': r'$a$ est une valeur approchée de $A$ à $\varepsilon$ près exactement quand $|A - a| \leq \varepsilon$. '
                    r'L’inégalité de la question d’avant donne cette majoration ; il reste à choisir la bonne valeur de $x$.',
        'methode': [r'Trouver $x$ pour que $A$ soit le nombre demandé (ici $4 + x^2 = 4{,}16$, donc $x = 0{,}4$).',
                    r'Remplacer dans l’inégalité : $|A - a| \leq$ un nombre.',
                    r'Vérifier que ce nombre est $\leq$ la précision demandée, puis conclure.'],
        'exemple_enonce': r'On sait que $\left|\sqrt{1 + x} - \left(1 + \dfrac{x}{2}\right)\right| \leq \dfrac{x^2}{8}$ pour $x \geq 0$. '
                          r'Donner une valeur approchée de $\sqrt{1{,}02}$ à $10^{-4}$ près.',
        'exemple_solution': r'Avec $x = 0{,}02$ : $\left|\sqrt{1{,}02} - 1{,}01\right| \leq \dfrac{0{,}0004}{8} = 0{,}00005 \leq 10^{-4}$.</p><p>'
                            r'Donc $1{,}01$ est une valeur approchée de $\sqrt{1{,}02}$ à $10^{-4}$ près.',
        'piege': 'Donner un résultat de calculatrice : la question demande de le justifier par l’inégalité.',
        'sur_le_site': [q(1349, 'cc2-tcs-katiba-2026-b19'), q(1349, 'cc2-tcs-katiba-2026-b18')],
    },
    {
        'slug': 'tc-inegalite-carre-positif', 'chapitre': OR,
        'type_question': 'Démontrer une inégalité', 'technique': 'Un carré est positif',
        'titre': r'Montrer que $a + \dfrac{1}{a} \geq 2$ pour $a > 0$',
        'resume': r'Passe tout d’un côté : il apparaît un carré, $\dfrac{(a - 1)^2}{a} \geq 0$.',
        'signaux': [r'Inégalités de la forme $\geq 2$, $\geq 9$, $a + b \geq 2\sqrt{ab}$.',
                    r'Des nombres strictement positifs dans l’énoncé.'],
        'pourquoi': r'Beaucoup d’inégalités classiques viennent de $(u - v)^2 \geq 0$. On étudie le signe de la différence '
                    r'et on reconnaît une identité remarquable.',
        'methode': [r'Calculer la différence des deux membres.',
                    r'Réduire au même dénominateur (positif) et reconnaître $(u - v)^2$ au numérateur.',
                    'Conclure : un carré est positif.'],
        'exemple_enonce': r'Montrer que pour $a, b > 0$ : $a + b \geq 2\sqrt{ab}$.',
        'exemple_solution': r'$a + b - 2\sqrt{ab} = (\sqrt{a})^2 - 2\sqrt{a}\sqrt{b} + (\sqrt{b})^2 = (\sqrt{a} - \sqrt{b})^2 \geq 0$.</p><p>'
                            r'Donc $a + b \geq 2\sqrt{ab}$.',
        'piege': r'Partir de l’inégalité à démontrer et arriver à « $0 \geq 0$ » : on a démontré dans le mauvais sens.',
        'sur_le_site': [q(605, 'ordre-tcs-rev-dm2-b3'), q(609, 'ordre-tcs-rev-dm6-b3'),
                        q(1348, 'ds2-tcs-fidni-2026-preparation-b29')],
    },

    # ───────────────────────────── Polynômes
    {
        'slug': 'tc-factoriser-racine', 'chapitre': PO,
        'type_question': 'Factoriser un polynôme', 'technique': 'Racine évidente et division',
        'titre': r'Factoriser $P(x)$ quand on connaît une racine',
        'resume': r'$P(a) = 0$ $\Rightarrow$ $P(x) = (x - a)Q(x)$, avec $Q$ trouvé par division ou identification.',
        'signaux': [r'« Vérifier que $1$ est une racine de $P$ », « montrer que $P$ est divisible par $x + 1$ ».'],
        'pourquoi': r'Si $a$ est racine, $(x - a)$ divise $P$ : le degré baisse de $1$. Un polynôme de degré $3$ devient '
                    r'(degré $1$) $\times$ (trinôme), et le trinôme se traite avec $\Delta$.',
        'methode': [r'Calculer $P(a)$ et trouver $0$.',
                    r'Diviser $P(x)$ par $x - a$ (division euclidienne), ou écrire $P(x) = (x - a)(bx^2 + cx + d)$ et identifier.',
                    r'Factoriser le trinôme restant si possible.'],
        'exemple_enonce': r'Factoriser $P(x) = x^3 - 3x + 2$.',
        'exemple_solution': r'$P(1) = 1 - 3 + 2 = 0$, donc $P(x) = (x - 1)(x^2 + x - 2)$.</p><p>'
                            r'Et $x^2 + x - 2 = (x - 1)(x + 2)$. Donc $P(x) = (x - 1)^2(x + 2)$.',
        'piege': r'Diviser par $x + a$ quand $a$ est racine : c’est par $x - a$.',
        'sur_le_site': [q(1319, 'polynomes-tcf-ar-ex8-b3'), q(1320, 'polynomes-tcf-ar-ex9-b3-1'), q(1315, 'polynomes-tcf-ar-ex16-b2-1')],
    },
    {
        'slug': 'tc-parametre-racine', 'chapitre': PO,
        'type_question': 'Trouver un paramètre', 'technique': 'P(α) = 0',
        'titre': r'Trouver $\alpha$ pour que $P$ soit divisible par $x + 1$',
        'resume': r'Divisible par $x - a$ $\iff$ $P(a) = 0$ : une équation en $\alpha$.',
        'signaux': [r'« Déterminer $\alpha$ (ou $a$, $b$) pour que $P$ soit divisible par… » ou « pour que $2$ soit racine ».'],
        'pourquoi': r'Pas besoin de diviser avec un paramètre : la condition « divisible » se traduit en une égalité, '
                    r'qu’on résout comme une équation ordinaire.',
        'methode': [r'Traduire : divisible par $x - a$ $\iff$ $P(a) = 0$ (attention : $x + 1 = x - (-1)$).',
                    r'Calculer $P(a)$ en fonction du paramètre et résoudre $P(a) = 0$.',
                    'Deux paramètres : deux racines, donc un système de deux équations.'],
        'exemple_enonce': r'Trouver $m$ pour que $P(x) = x^3 + mx^2 - 4$ soit divisible par $x - 2$.',
        'exemple_solution': r'$P(2) = 8 + 4m - 4 = 4 + 4m$.</p><p>$P(2) = 0 \iff m = -1$.',
        'piege': r'Pour « divisible par $x + 1$ », calculer $P(1)$ au lieu de $P(-1)$.',
        'sur_le_site': [q(1319, 'polynomes-tcf-ar-ex8-b2'), q(1320, 'polynomes-tcf-ar-ex9-b2'), q(1318, 'polynomes-tcf-ar-ex7-b3')],
    },
    {
        'slug': 'tc-inequation-polynome', 'chapitre': PO,
        'type_question': r'Résoudre P(x) ≥ 0', 'technique': 'Factoriser puis tableau de signes',
        'titre': r'Résoudre $P(x) \leq 0$ pour un polynôme de degré $3$',
        'resume': 'Factorise, puis fais un tableau de signes avec une ligne par facteur.',
        'signaux': [r'« Résoudre $P(x) \leq 0$ » après une question de factorisation.'],
        'pourquoi': 'Le signe d’un produit se lit facteur par facteur. Développé, le polynôme ne dit rien de son signe.',
        'methode': ['Reprendre la factorisation obtenue avant.',
                    r'Une ligne par facteur dans le tableau : signe de $ax + b$, signe du trinôme ($\Delta$).',
                    r'Multiplier les signes colonne par colonne et lire l’ensemble des solutions (crochets selon $<$ ou $\leq$).'],
        'exemple_enonce': r'Résoudre $(x - 1)(x^2 - 4) \geq 0$.',
        'exemple_solution': r'$(x - 1)(x - 2)(x + 2) \geq 0$. Les facteurs s’annulent en $-2$, $1$, $2$.</p><p>'
                            r'Produit : négatif sur $]-\infty, -2[$, positif sur $]-2, 1[$, négatif sur $]1, 2[$, positif sur $]2, +\infty[$.</p><p>'
                            r'Donc $S = [-2, 1] \cup [2, +\infty[$.',
        'piege': r'Diviser les deux membres par un facteur dont on ne connaît pas le signe.',
        'sur_le_site': [q(1320, 'polynomes-tcf-ar-ex9-b3-3'), q(1317, 'polynomes-tcf-ar-ex3-b7'), q(1240, 'polynomes-tc-haddar-ex5-b3')],
    },
    {
        'slug': 'tc-identification-coefficients', 'chapitre': PO,
        'type_question': 'Trouver des coefficients', 'technique': 'Égalité de deux polynômes',
        'titre': r'Trouver $a$, $b$, $c$ tels que $P(x) = (x + 1)(ax^2 + bx + c)$',
        'resume': 'Développe, puis égalise les coefficients de même degré.',
        'signaux': [r'« Déterminer les réels $a$, $b$, $c$ tels que… » avec une égalité vraie pour tout $x$.'],
        'pourquoi': 'Deux polynômes sont égaux pour tout $x$ si et seulement si leurs coefficients de même degré sont '
                    'égaux : on obtient un petit système.',
        'methode': ['Développer et ordonner le membre de droite.',
                    r'Écrire l’égalité des coefficients de $x^3$, $x^2$, $x$, puis des constantes.',
                    'Résoudre le système (il est souvent « en escalier »).'],
        'exemple_enonce': r'Trouver $a, b, c$ tels que $2x^3 - x^2 + x - 2 = (x - 1)(ax^2 + bx + c)$.',
        'exemple_solution': r'$(x - 1)(ax^2 + bx + c) = ax^3 + (b - a)x^2 + (c - b)x - c$.</p><p>'
                            r'$a = 2$, $b - a = -1$, $c - b = 1$, $-c = -2$, donc $a = 2$, $b = 1$, $c = 2$.',
        'piege': 'Oublier un coefficient nul : s’il n’y a pas de $x^2$ à gauche, son coefficient vaut $0$.',
        'sur_le_site': [q(1319, 'polynomes-tcf-ar-ex8-b3'), q(1311, 'polynomes-tcf-ar-ex12-b1-1')],
    },

    # ───────────────────────────── Équations, inéquations et systèmes
    {
        'slug': 'tc-trinome-signe', 'chapitre': EQ,
        'type_question': 'Inéquation du second degré', 'technique': 'Signe du trinôme',
        'titre': r'Résoudre $2x^2 - x - 1 \leq 0$',
        'resume': r'Signe de $a$ à l’extérieur des racines, signe contraire entre elles.',
        'signaux': [r'Un trinôme $ax^2 + bx + c$ comparé à $0$.'],
        'pourquoi': r'Avec deux racines, $ax^2 + bx + c = a(x - x_1)(x - x_2)$ : le produit change de signe en chaque '
                    r'racine. D’où la règle, sans refaire de tableau.',
        'methode': [r'Calculer $\Delta = b^2 - 4ac$.',
                    r'$\Delta > 0$ : racines $x_1, x_2$ ; signe de $a$ à l’extérieur, signe contraire entre.',
                    r'$\Delta = 0$ : signe de $a$, nul en $-\dfrac{b}{2a}$. $\Delta < 0$ : toujours du signe de $a$.'],
        'exemple_enonce': r'Résoudre $-x^2 + 4x - 3 > 0$.',
        'exemple_solution': r'$\Delta = 16 - 12 = 4$, racines $1$ et $3$. $a = -1 < 0$ : le trinôme est positif entre les racines.</p><p>'
                            r'Donc $S = ]1, 3[$.',
        'piege': r'Oublier le signe de $a$ : avec $a < 0$, c’est l’inverse de $a > 0$.',
        'sur_le_site': [q(1315, 'polynomes-tcf-ar-ex16-b1'), q(1297, 'second-degre-tcs-haddar-ex5-b1-4')],
    },
    {
        'slug': 'tc-somme-produit-racines', 'chapitre': EQ,
        'type_question': 'Calculer avec les racines sans les connaître', 'technique': 'Somme et produit des racines',
        'titre': r'Calculer $\alpha^2\beta + \alpha\beta^2$ sans calculer $\alpha$ et $\beta$',
        'resume': r'$\alpha + \beta = -\dfrac{b}{a}$, $\alpha\beta = \dfrac{c}{a}$ : exprime tout avec $S$ et $P$.',
        'signaux': [r'« Sans calculer les racines… », « déterminer $m$ pour que les racines soient de même signe… ».'],
        'pourquoi': r'Les racines peuvent être compliquées ($\sqrt{\ldots}$), mais leur somme et leur produit se lisent '
                    r'sur les coefficients. Toute expression symétrique s’écrit avec $S$ et $P$.',
        'methode': [r'Vérifier que $\Delta > 0$ (sinon pas de racines réelles).',
                    r'Écrire $S = \alpha + \beta = -\dfrac{b}{a}$ et $P = \alpha\beta = \dfrac{c}{a}$.',
                    r'Réécrire l’expression : $\alpha^2 + \beta^2 = S^2 - 2P$, $\dfrac{1}{\alpha} + \dfrac{1}{\beta} = \dfrac{S}{P}$…',
                    r'Signe des racines : même signe si $P > 0$, alors du signe de $S$.'],
        'exemple_enonce': r'$\alpha$ et $\beta$ sont les racines de $x^2 - 5x + 3 = 0$. Calculer $\alpha^2 + \beta^2$.',
        'exemple_solution': r'$\Delta = 13 > 0$. $S = 5$, $P = 3$.</p><p>Donc $\alpha^2 + \beta^2 = S^2 - 2P = 25 - 6 = 19$.',
        'piege': r'Oublier le signe moins : $S = -\dfrac{b}{a}$, pas $\dfrac{b}{a}$.',
        'sur_le_site': [q(1298, 'second-degre-tcs-haddar-ex6-b3'), q(1288, 'equations-tc-haddar-ar-ex19-b2'),
                        q(1293, 'second-degre-tcs-haddar-ex10-b1')],
    },
    {
        'slug': 'tc-inequation-quotient', 'chapitre': EQ,
        'type_question': 'Inéquation avec des fractions', 'technique': 'Tout d’un côté, tableau de signes',
        'titre': r'Résoudre $\dfrac{x + 1}{x - 1} > \dfrac{x - 1}{x + 1}$',
        'resume': 'Ne multiplie pas par un dénominateur : passe tout à gauche et étudie le signe du quotient.',
        'signaux': [r'Un $x$ au dénominateur dans une inéquation.'],
        'pourquoi': r'Multiplier par $x - 1$ garde ou retourne l’inégalité selon son signe, qu’on ne connaît pas. '
                    r'Comparer à $0$ un seul quotient évite le problème.',
        'methode': ['Écrire les valeurs interdites.',
                    r'Passer tout à gauche et réduire au même dénominateur : $\dfrac{N(x)}{D(x)} > 0$.',
                    r'Tableau de signes de $N$ et de $D$, puis du quotient (double barre aux valeurs interdites).'],
        'exemple_enonce': r'Résoudre $\dfrac{2x}{x - 3} \geq 1$.',
        'exemple_solution': r'$x \neq 3$. $\dfrac{2x}{x - 3} - 1 = \dfrac{x + 3}{x - 3} \geq 0$.</p><p>'
                            r'Le quotient est positif ou nul pour $x \leq -3$ ou $x > 3$. Donc $S = ]-\infty, -3] \cup ]3, +\infty[$.',
        'piege': r'Écrire $2x \geq x - 3$ (on a multiplié par $x - 3$ sans connaître son signe).',
        'sur_le_site': [q(1297, 'second-degre-tcs-haddar-ex5-b1-4'), q(1048, 'equations-tc-fidni-ex06-b1-1')],
    },
    {
        'slug': 'tc-changement-variable', 'chapitre': EQ,
        'type_question': 'Équation bicarrée ou « déguisée »', 'technique': 'Changement de variable',
        'titre': r'Résoudre $2x^4 + x^2 - 3 = 0$',
        'resume': r'Pose $X = x^2$ (ou $X = |x|$, $X = \dfrac{2x + 1}{x - 3}$) : on retombe sur un trinôme.',
        'signaux': [r'La même expression apparaît au carré et seule : $x^4$ et $x^2$, $|x|^2$ et $|x|$, $(\ldots)^2$ et $(\ldots)$.'],
        'pourquoi': r'Le changement de variable transforme l’équation en $aX^2 + bX + c = 0$, qu’on sait résoudre. On revient '
                    r'ensuite à $x$ en gardant seulement les valeurs possibles ($X = x^2 \geq 0$).',
        'methode': [r'Poser $X$ = l’expression qui se répète.',
                    r'Résoudre le trinôme en $X$.',
                    r'Revenir à $x$ : rejeter $X < 0$ si $X = x^2$ ou $X = |x|$, puis résoudre $x^2 = X$.'],
        'exemple_enonce': r'Résoudre $x^4 - 5x^2 + 4 = 0$.',
        'exemple_solution': r'Avec $X = x^2$ : $X^2 - 5X + 4 = 0$, donc $X = 1$ ou $X = 4$.</p><p>'
                            r'$x^2 = 1$ ou $x^2 = 4$. Donc $S = \{-2, -1, 1, 2\}$.',
        'piege': r'S’arrêter aux valeurs de $X$ : la question porte sur $x$.',
        'sur_le_site': [q(1295, 'second-degre-tcs-haddar-ex3-b1-3'), q(1300, 'second-degre-tcs-haddar-ex9-b1'),
                        q(1283, 'equations-tc-haddar-ar-ex14-b3-2')],
    },
    {
        'slug': 'tc-systeme-determinant', 'chapitre': EQ,
        'type_question': 'Système de deux équations', 'technique': 'Méthode du déterminant',
        'titre': r'Résoudre un système $2 \times 2$ avec le déterminant',
        'resume': r'$D = ab’ - a’b$ ; si $D \neq 0$ : $x = \dfrac{D_x}{D}$, $y = \dfrac{D_y}{D}$.',
        'signaux': [r'« Par la méthode du déterminant », ou un système avec un paramètre $m$.'],
        'pourquoi': r'Le déterminant dit tout de suite s’il y a une solution unique ($D \neq 0$). Avec un paramètre, '
                    r'c’est la méthode la plus sûre : on discute selon que $D$ s’annule ou non.',
        'methode': [r'Système $ax + by = c$, $a’x + b’y = c’$ : calculer $D = ab’ - a’b$.',
                    r'Si $D \neq 0$ : $D_x = cb’ - c’b$, $D_y = ac’ - a’c$, puis $x = \dfrac{D_x}{D}$, $y = \dfrac{D_y}{D}$.',
                    r'Si $D = 0$ : pas de solution ou une infinité (remplacer et regarder).'],
        'exemple_enonce': r'Résoudre $\begin{cases} 2x + 3y = 7 \\ x - y = 1 \end{cases}$',
        'exemple_solution': r'$D = 2 \times (-1) - 1 \times 3 = -5$, $D_x = 7 \times (-1) - 1 \times 3 = -10$, '
                            r'$D_y = 2 \times 1 - 1 \times 7 = -5$.</p><p>Donc $x = 2$ et $y = 1$ : $S = \{(2, 1)\}$.',
        'piege': r'Mélanger l’ordre dans $D_y$ : la colonne des constantes remplace celle des $y$.',
        'sur_le_site': [q(1052, 'equations-tc-fidni-ex10-b1-1'), q(1053, 'equations-tc-fidni-ex11-b2'), q(1053, 'equations-tc-fidni-ex11-b3')],
    },

    # ───────────────────────────── Calcul trigonométrique
    {
        'slug': 'tc-angles-associes', 'chapitre': TR,
        'type_question': 'Simplifier une expression', 'technique': 'Angles associés',
        'titre': r'Simplifier $\cos(\pi - x) + \sin\left(\dfrac{\pi}{2} + x\right)$',
        'resume': r'Lis chaque angle sur le cercle : symétrique ($-x$, $\pi - x$, $\pi + x$) ou quart de tour ($\frac{\pi}{2} \pm x$).',
        'signaux': [r'Des angles $\pi - x$, $\pi + x$, $\dfrac{\pi}{2} - x$, $\dfrac{\pi}{2} + x$, ou des mesures comme $\dfrac{5\pi}{6}$.'],
        'pourquoi': r'Ces angles sont les symétriques de $x$ sur le cercle : leurs cosinus et sinus sont ceux de $x$, au '
                    r'signe près ou échangés. On ramène tout à $\cos x$ et $\sin x$.',
        'methode': [r'$\cos(-x) = \cos x$, $\sin(-x) = -\sin x$ ; $\cos(\pi - x) = -\cos x$, $\sin(\pi - x) = \sin x$.',
                    r'$\cos(\pi + x) = -\cos x$, $\sin(\pi + x) = -\sin x$.',
                    r'$\cos\left(\frac{\pi}{2} - x\right) = \sin x$, $\sin\left(\frac{\pi}{2} - x\right) = \cos x$, '
                    r'$\cos\left(\frac{\pi}{2} + x\right) = -\sin x$, $\sin\left(\frac{\pi}{2} + x\right) = \cos x$.'],
        'exemple_enonce': r'Calculer $\cos\dfrac{5\pi}{6}$.',
        'exemple_solution': r'$\dfrac{5\pi}{6} = \pi - \dfrac{\pi}{6}$, donc $\cos\dfrac{5\pi}{6} = -\cos\dfrac{\pi}{6}$.</p><p>'
                            r'Donc $\cos\dfrac{5\pi}{6} = -\dfrac{\sqrt{3}}{2}$.',
        'piege': 'Apprendre les formules sans le cercle : dessiner le point évite les erreurs de signe.',
        'sur_le_site': [q(853, 'trigo-tc-fidni-ex03-b1-1'), q(1059, 'trigo-tc-fidni-ex12-b2'), q(1059, 'trigo-tc-fidni-ex12-b4')],
    },
    {
        'slug': 'tc-equation-trigo', 'chapitre': TR,
        'type_question': 'Équation trigonométrique', 'technique': 'Deux familles de solutions',
        'titre': r'Résoudre $\sin x = \dfrac{1}{2}$ dans un intervalle',
        'resume': r'$\sin x = \sin a$ : $x = a + 2k\pi$ ou $x = \pi - a + 2k\pi$, puis garde ceux de l’intervalle.',
        'signaux': [r'« Résoudre dans $[0, 2\pi[$ (ou $]-\pi, \pi]$)… » avec $\cos x$, $\sin x$ ou $\tan x$ égal à un nombre.'],
        'pourquoi': r'Sur le cercle, deux points ont le même sinus (symétriques par rapport à l’axe vertical) et deux ont '
                    r'le même cosinus (symétriques par rapport à l’axe horizontal). D’où deux familles.',
        'methode': [r'Reconnaître une valeur usuelle : $\dfrac{1}{2} = \sin\dfrac{\pi}{6}$.',
                    r'$\cos x = \cos a$ : $x = a + 2k\pi$ ou $x = -a + 2k\pi$. $\sin x = \sin a$ : $x = a + 2k\pi$ ou $x = \pi - a + 2k\pi$. '
                    r'$\tan x = \tan a$ : $x = a + k\pi$.',
                    'Donner à $k$ des valeurs entières et garder les solutions dans l’intervalle.'],
        'exemple_enonce': r'Résoudre $\cos x = -\dfrac{\sqrt{2}}{2}$ dans $[0, 2\pi[$.',
        'exemple_solution': r'$-\dfrac{\sqrt{2}}{2} = \cos\dfrac{3\pi}{4}$, donc $x = \dfrac{3\pi}{4} + 2k\pi$ ou $x = -\dfrac{3\pi}{4} + 2k\pi$.</p><p>'
                            r'Dans $[0, 2\pi[$ : $S = \left\{\dfrac{3\pi}{4}, \dfrac{5\pi}{4}\right\}$.',
        'piege': r'Oublier la deuxième famille : il y a presque toujours deux solutions par tour.',
        'sur_le_site': [q(1061, 'trigo-tc-fidni-ex14-b4'), q(1067, 'trigo-tc-fidni-ex20-b4'), q(1069, 'trigo-tc-fidni-ex22-b2')],
    },
    {
        'slug': 'tc-inequation-cercle', 'chapitre': TR,
        'type_question': 'Inéquation trigonométrique', 'technique': 'Lecture sur le cercle',
        'titre': r'Résoudre $\cos x < -\dfrac{1}{2}$ dans $]-\pi, \pi]$',
        'resume': 'Place les angles limites sur le cercle, puis lis l’arc qui convient.',
        'signaux': [r'$\cos x$ ou $\sin x$ comparé à un nombre.'],
        'pourquoi': r'$\cos x$ est l’abscisse du point du cercle, $\sin x$ son ordonnée. « $\cos x < -\frac{1}{2}$ » = '
                    r'les points à gauche de la droite verticale $x = -\frac{1}{2}$ : un arc qu’on lit directement.',
        'methode': ['Résoudre d’abord l’égalité (les angles limites).',
                    r'Tracer la droite verticale (pour $\cos$) ou horizontale (pour $\sin$) sur le cercle.',
                    'Repérer l’arc qui convient et l’écrire dans l’intervalle demandé (parfois en deux morceaux).'],
        'exemple_enonce': r'Résoudre $\sin x \geq \dfrac{1}{2}$ dans $[0, 2\pi[$.',
        'exemple_solution': r'$\sin x = \dfrac{1}{2}$ pour $x = \dfrac{\pi}{6}$ et $x = \dfrac{5\pi}{6}$. Les points d’ordonnée '
                            r'$\geq \frac{1}{2}$ sont sur l’arc du haut entre eux.</p><p>Donc $S = \left[\dfrac{\pi}{6}, \dfrac{5\pi}{6}\right]$.',
        'piege': r'Dans $]-\pi, \pi]$, un arc qui passe par $\pi$ s’écrit en deux morceaux : $\left]-\pi, -\frac{2\pi}{3}\right[ \cup \left]\frac{2\pi}{3}, \pi\right]$.',
        'sur_le_site': [q(1063, 'trigo-tc-fidni-ex16-b2'), q(1063, 'trigo-tc-fidni-ex16-b1'), q(1069, 'trigo-tc-fidni-ex22-b3')],
    },
    {
        'slug': 'tc-cos-sin-relation', 'chapitre': TR,
        'type_question': 'Calculer cos x, sin x ou tan x', 'technique': r'cos² x + sin² x = 1',
        'titre': r'Trouver $\sin x$ quand on connaît $\cos x$ (ou $\tan x$)',
        'resume': r'$\sin^2 x = 1 - \cos^2 x$, puis le signe vient de l’intervalle de $x$.',
        'signaux': [r'« Sachant que $\cos x = \ldots$ et $x \in \left]\frac{\pi}{2}, \pi\right[$, calculer $\sin x$ ».',
                    r'« Connaissant $\tan x$, trouver $\cos x$ ».'],
        'pourquoi': r'La relation $\cos^2 x + \sin^2 x = 1$ donne $\sin x$ au signe près ; l’intervalle dit dans quel quart '
                    r'du cercle est le point, donc le signe. Avec $\tan x$ : $1 + \tan^2 x = \dfrac{1}{\cos^2 x}$.',
        'methode': [r'Calculer $\sin^2 x = 1 - \cos^2 x$ (ou $\cos^2 x = \dfrac{1}{1 + \tan^2 x}$).',
                    'Lire le signe sur le cercle selon l’intervalle.',
                    r'Prendre la racine avec ce signe ; $\tan x = \dfrac{\sin x}{\cos x}$ si besoin.'],
        'exemple_enonce': r'$\cos x = -\dfrac{3}{5}$ et $x \in \left]\dfrac{\pi}{2}, \pi\right[$. Calculer $\sin x$ et $\tan x$.',
        'exemple_solution': r'$\sin^2 x = 1 - \dfrac{9}{25} = \dfrac{16}{25}$ et $\sin x > 0$ sur cet intervalle, donc $\sin x = \dfrac{4}{5}$.</p><p>'
                            r'Donc $\tan x = \dfrac{4/5}{-3/5} = -\dfrac{4}{3}$.',
        'piege': r'Écrire $\sin x = \sqrt{1 - \cos^2 x}$ sans regarder le signe.',
        'sur_le_site': [q(1060, 'trigo-tc-fidni-ex13-b2'), q(1065, 'trigo-tc-fidni-ex18-b4'), q(1064, 'trigo-tc-fidni-ex17-b1')],
    },
]
