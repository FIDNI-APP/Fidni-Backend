"""Astuces de 1ère Bac SM — les 6 chapitres qui ont des exercices et des devoirs sur le site (30/11/2026) : logique,
ensembles et applications, généralités sur les fonctions, suites, limites, barycentre. Choisies à partir des questions
du site ; le programme du niveau est respecté (pas de dérivée avant le chapitre Dérivation : monotonie par le taux de
variation ou les composées).

Même format que astuces_2sm.py ; `sur_le_site` renvoie aux questions par numéro de contenu et id de bloc.
"""
NIVEAU = '1ère Bac SM'

LO = 'Logique mathématique'
EA = 'Ensembles et applications'
GF = 'Généralités sur les fonctions'
SU = 'Suites numériques'
LI = "Limites d'une fonction"
BA = 'Barycentre dans le plan'


def q(contenu, bloc, note=''):
    r = {'id': contenu, 'bloc': bloc}
    if note:
        r['note'] = note
    return r


ASTUCES = [
    # ───────────────────────────── Logique
    {
        'slug': '1sm-recurrence', 'chapitre': LO,
        'type_question': r'Propriété vraie pour tout n', 'technique': 'Raisonnement par récurrence',
        'titre': r'Démontrer une propriété « pour tout $n \in \mathbb{N}$ »',
        'resume': r'Initialisation, puis hérédité : on suppose $P(n)$ et on montre $P(n + 1)$.',
        'signaux': [r'« Montrer par récurrence… », ou une propriété en $n$ (divisibilité, inégalité, formule de somme).',
                    r'$P(n + 1)$ se fabrique à partir de $P(n)$ : $S_{n+1} = S_n + \ldots$, $u_{n+1} = f(u_n)$.'],
        'pourquoi': r'On ne peut pas vérifier une infinité de cas. La récurrence enchaîne : vrai pour le premier, et '
                    r'« vrai pour $n$ » entraîne « vrai pour $n + 1$ », donc vrai pour tous.',
        'methode': [r'Initialisation : vérifier $P(n_0)$ pour le premier entier.',
                    r'Hérédité : supposer $P(n)$ vrai pour un $n \geq n_0$ fixé.',
                    r'Écrire $P(n + 1)$, faire apparaître $P(n)$ dedans et l’utiliser.',
                    r'Conclure : « par récurrence, pour tout $n \geq n_0$, $P(n)$ ».'],
        'exemple_enonce': r'Montrer que pour tout $n \in \mathbb{N}$, $4^n - 1$ est divisible par $3$.',
        'exemple_solution': r'Pour $n = 0$ : $4^0 - 1 = 0$, divisible par $3$.</p><p>Si $4^n - 1 = 3k$, alors '
                            r'$4^{n+1} - 1 = 4 \times 4^n - 1 = 4(3k + 1) - 1 = 3(4k + 1)$.</p><p>'
                            r'Donc, par récurrence, $4^n - 1$ est divisible par $3$ pour tout $n$.',
        'piege': r'Écrire « supposons $P(n)$ vrai pour tout $n$ » : c’est supposer ce qu’on veut démontrer.',
        'sur_le_site': [q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b14'), q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b30'),
                        q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b16')],
    },
    {
        'slug': '1sm-absurde', 'chapitre': LO,
        'type_question': r'Montrer qu’une chose est impossible', 'technique': 'Raisonnement par l’absurde',
        'titre': r'Montrer que $\sqrt{3n + 2027}$ n’est jamais un entier',
        'resume': 'Suppose le contraire et arrive à une contradiction.',
        'signaux': [r'« Montrer que … $\notin \mathbb{N}$ », « … $\neq$ … », « n’est pas rationnel », « ne s’annule pas ».',
                    'Une conclusion négative, difficile à montrer directement.'],
        'pourquoi': 'Une négation se démontre mal directement. En supposant le contraire, on obtient une égalité ou un '
                    'objet concret (un entier, une fraction) avec lequel calculer, jusqu’à une impossibilité.',
        'methode': ['Écrire : « Supposons que … » (la négation de ce qu’on veut).',
                    'Traduire cette hypothèse en égalité et calculer.',
                    r'Arriver à une contradiction (un carré qui laisse un reste impossible, $1 = 0$…).',
                    'Conclure : l’hypothèse est fausse.'],
        'exemple_enonce': r'Montrer que $\sqrt{3n + 2}$ n’est jamais un entier ($n \in \mathbb{N}$).',
        'exemple_solution': r'Supposons $\sqrt{3n + 2} = k \in \mathbb{N}$ : $k^2 = 3n + 2$, le reste de $k^2$ par $3$ est $2$.</p><p>'
                            r'Or $k = 3p$, $3p + 1$ ou $3p + 2$ donne $k^2$ de reste $0$, $1$ ou $1$ : jamais $2$.</p><p>'
                            r'Donc $\sqrt{3n + 2} \notin \mathbb{N}$.',
        'piege': 'Oublier d’écrire clairement l’hypothèse au début : on ne sait plus ce qui est contredit.',
        'sur_le_site': [q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b10'), q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b26'),
                        q(393, 'logique-ens-app-1sm-ex10-b3')],
    },
    {
        'slug': '1sm-contraposee', 'chapitre': LO,
        'type_question': r'Implication « … ⇒ (… ou …) »', 'technique': 'Raisonnement par contraposée',
        'titre': r'Montrer $P \Rightarrow (Q \text{ ou } R)$ par contraposée',
        'resume': r'Montre plutôt « non $Q$ et non $R$ » $\Rightarrow$ « non $P$ ».',
        'signaux': [r'Une conclusion avec « ou » : $(x \geq -3 \text{ ou } y \geq -3)$.',
                    r'« En utilisant un raisonnement par contraposée ».'],
        'pourquoi': r'Un « ou » est difficile à obtenir directement. Sa négation est un « et » : deux hypothèses '
                    r'qu’on peut utiliser ensemble. $P \Rightarrow Q$ et (non $Q$) $\Rightarrow$ (non $P$) disent la même chose.',
        'methode': [r'Écrire la négation de la conclusion : « non ($Q$ ou $R$) » = « non $Q$ et non $R$ » (De Morgan).',
                    r'Partir de ces deux hypothèses et calculer.',
                    r'Arriver à « non $P$ », puis conclure par contraposée.'],
        'exemple_enonce': r'Montrer que pour $x, y$ réels : $x + y > 2 \Rightarrow (x > 1 \text{ ou } y > 1)$.',
        'exemple_solution': r'Contraposée : supposons $x \leq 1$ et $y \leq 1$. Alors $x + y \leq 2$.</p><p>'
                            r'Donc, par contraposée, $x + y > 2 \Rightarrow (x > 1 \text{ ou } y > 1)$.',
        'piege': r'Écrire la négation de « $x \geq -3$ ou $y \geq -3$ » avec un « ou » : c’est « $x < -3$ ET $y < -3$ ».',
        'sur_le_site': [q(348, 'dc1-1sm-2026-belkhatir-b15'), q(348, 'dc1-1sm-2026-belkhatir-b31'), q(248, 'controle1-1sm-2018-b6')],
    },
    {
        'slug': '1sm-disjonction-cas', 'chapitre': LO,
        'type_question': r'Propriété qui dépend d’un cas', 'technique': 'Disjonction des cas',
        'titre': 'Traiter séparément les cas possibles',
        'resume': r'Reste de la division ($a = 3k$, $3k + 1$, $3k + 2$), parité, signe de $x$ : un calcul par cas.',
        'signaux': [r'« Quels sont les restes possibles de $a^2$ par $3$ ? », « $np$ est pair ou… ».',
                    r'Une valeur absolue, une racine $\sqrt{x^2 + 1} - x$ qui dépend du signe de $x$.'],
        'pourquoi': 'Quand un seul calcul ne marche pas pour tous, on découpe en cas qui couvrent toutes les '
                    'possibilités ; chaque cas devient simple.',
        'methode': [r'Lister les cas sans en oublier : $x \geq 0$ / $x < 0$, $n$ pair / impair, restes $0, 1, \ldots, d - 1$.',
                    'Démontrer la propriété dans chaque cas.',
                    'Conclure : la propriété est vraie dans tous les cas.'],
        'exemple_enonce': r'Montrer que pour tout réel $x$ : $\sqrt{x^2 + 1} - x > 0$.',
        'exemple_solution': r'Si $x < 0$ : $\sqrt{x^2 + 1} > 0$ et $-x > 0$, donc la somme est $> 0$.</p><p>'
                            r'Si $x \geq 0$ : $x^2 + 1 > x^2$, donc $\sqrt{x^2 + 1} > \sqrt{x^2} = x$.</p><p>'
                            r'Donc, dans tous les cas, $\sqrt{x^2 + 1} - x > 0$.',
        'piege': 'Oublier un cas (le reste $2$, ou $x = 0$) : la démonstration est incomplète.',
        'sur_le_site': [q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b9'), q(193, 'ds1-1sm-2016-b6'), q(348, 'dc1-1sm-2026-belkhatir-b22')],
    },
    {
        'slug': '1sm-negation-quantificateurs', 'chapitre': LO,
        'type_question': 'Négation d’une proposition', 'technique': 'Échanger ∀ et ∃',
        'titre': 'Écrire la négation d’une phrase avec des quantificateurs',
        'resume': r'$\forall$ devient $\exists$, $\exists$ devient $\forall$, et on nie la fin.',
        'signaux': [r'« Donner la négation de $p$ », « écrire à l’aide des quantificateurs ».'],
        'pourquoi': r'« Pour tout $x$, $P(x)$ » est faux dès qu’un seul $x$ ne marche pas : la négation est « il existe '
                    r'$x$ tel que non $P(x)$ ». On recommence pour chaque quantificateur, de gauche à droite.',
        'methode': [r'Remplacer chaque $\forall$ par $\exists$ et chaque $\exists$ par $\forall$, sans changer l’ordre.',
                    r'Nier la propriété finale : $<$ devient $\geq$, « et » devient « ou », $\Rightarrow$ : $P \Rightarrow Q$ devient « $P$ et non $Q$ ».',
                    r'Garder les ensembles ($x \in \mathbb{R}$) tels quels.'],
        'exemple_enonce': r'Nier : $(\forall x \in \mathbb{R})(\exists n \in \mathbb{N}) : n > x$.',
        'exemple_solution': r'$(\exists x \in \mathbb{R})(\forall n \in \mathbb{N}) : n \leq x$.',
        'piege': r'Nier « $P \Rightarrow Q$ » en « non $P \Rightarrow$ non $Q$ » : c’est « $P$ et non $Q$ ».',
        'sur_le_site': [q(777, 'dc1-1sm-2026-belkhatir-ibn-alyassamine-b3'), q(384, 'logique-ens-app-1sm-ex1-b1')],
    },

    # ───────────────────────────── Ensembles et applications
    {
        'slug': '1sm-injective', 'chapitre': EA,
        'type_question': 'L’application est-elle injective ?', 'technique': r'f(a) = f(b) ⇒ a = b',
        'titre': r'Montrer qu’une application est injective (ou ne l’est pas)',
        'resume': r'Injective : de $f(a) = f(b)$, déduis $a = b$. Pas injective : un seul contre-exemple.',
        'signaux': [r'« $f$ est-elle injective ? », « montrer que $f$ est injective », « en déduire que $f$ est non injective ».'],
        'pourquoi': r'Injective veut dire : deux éléments différents n’ont jamais la même image. On le prouve dans '
                    r'le sens « mêmes images $\Rightarrow$ mêmes éléments ». Pour le contraire, deux valeurs suffisent.',
        'methode': [r'Prendre $a$ et $b$ dans l’ensemble de départ avec $f(a) = f(b)$.',
                    r'Calculer jusqu’à $a = b$ (racines : élever au carré avec précaution ; fractions : produits en croix).',
                    r'Non injective : trouver $a \neq b$ avec $f(a) = f(b)$ (souvent donnés par une relation comme $f\left(\frac{1}{x}\right) = f(x)$).'],
        'exemple_enonce': r'$f : \mathbb{R} \to \mathbb{R}$, $f(x) = \dfrac{x}{x^2 + 1}$. $f$ est-elle injective ?',
        'exemple_solution': r'$f(2) = \dfrac{2}{5}$ et $f\left(\dfrac{1}{2}\right) = \dfrac{1/2}{5/4} = \dfrac{2}{5}$.</p><p>'
                            r'$2 \neq \dfrac{1}{2}$ et ils ont la même image : $f$ n’est pas injective.',
        'piege': r'Montrer « $a = b \Rightarrow f(a) = f(b)$ » : c’est vrai pour toute application, ça ne prouve rien.',
        'sur_le_site': [q(1306, 'ensembles-1sm-benyouness-ex5-b2'), q(1305, 'ensembles-1sm-benyouness-ex4-b2-2'),
                        q(1207, 'ds2-1sm-2020-benyouness-b11')],
    },
    {
        'slug': '1sm-surjective', 'chapitre': EA,
        'type_question': 'L’application est-elle surjective ?', 'technique': r'Résoudre f(x) = y',
        'titre': 'Montrer qu’une application est surjective (ou ne l’est pas)',
        'resume': r'Pour chaque $y$ de l’arrivée, résous $f(x) = y$ et vérifie que $x$ est dans le départ.',
        'signaux': [r'« $f$ est-elle surjective ? », « montrer que $f(x) \geq 2$ puis en déduire… ».'],
        'pourquoi': r'Surjective : tout élément de l’arrivée est atteint. Résoudre $f(x) = y$ donne l’antécédent. '
                    r'Une borne ($f(x) \geq 2$) prouve au contraire que certains $y$ ne sont jamais atteints.',
        'methode': [r'Prendre $y$ quelconque dans l’ensemble d’arrivée.',
                    r'Résoudre $f(x) = y$ et exprimer $x$ en fonction de $y$.',
                    r'Vérifier que ce $x$ est bien dans l’ensemble de départ.',
                    r'Non surjective : montrer un $y$ sans antécédent (par exemple $y < 2$ si $f(x) \geq 2$).'],
        'exemple_enonce': r'$f : [0, +\infty[ \to [1, +\infty[$, $f(x) = x^2 + 1$. $f$ est-elle surjective ?',
        'exemple_solution': r'Soit $y \geq 1$. $f(x) = y \iff x^2 = y - 1 \iff x = \sqrt{y - 1}$ (car $x \geq 0$), et $\sqrt{y - 1} \geq 0$.</p><p>'
                            r'Donc tout $y \geq 1$ a un antécédent : $f$ est surjective.',
        'piege': 'Oublier de vérifier que l’antécédent trouvé appartient à l’ensemble de départ.',
        'sur_le_site': [q(1306, 'ensembles-1sm-benyouness-ex5-b3'), q(1305, 'ensembles-1sm-benyouness-ex4-b3-2'),
                        q(1207, 'ds2-1sm-2020-benyouness-b15')],
    },
    {
        'slug': '1sm-bijection-reciproque', 'chapitre': EA,
        'type_question': 'Bijection et application réciproque', 'technique': r'Une unique solution de f(x) = y',
        'titre': r'Montrer que $f$ est bijective et trouver $f^{-1}$',
        'resume': r'Une seule résolution de $f(x) = y$ donne les deux : unique solution et formule de $f^{-1}(y)$.',
        'signaux': [r'« Montrer que $f$ est bijective, puis déterminer sa bijection réciproque ».'],
        'pourquoi': r'Bijective = chaque $y$ a exactement un antécédent. En résolvant $f(x) = y$, on obtient cet '
                    r'antécédent unique, et c’est justement $f^{-1}(y)$.',
        'methode': [r'Soit $y$ dans l’ensemble d’arrivée : résoudre $f(x) = y$.',
                    r'Montrer qu’il y a une seule solution, dans l’ensemble de départ.',
                    r'Conclure : $f$ bijective et $f^{-1}(y) =$ cette solution (renommer la variable si on veut $f^{-1}(x)$).'],
        'exemple_enonce': r'$f : ]1, +\infty[ \to ]0, +\infty[$, $f(x) = \dfrac{1}{x - 1}$. Trouver $f^{-1}$.',
        'exemple_solution': r'Soit $y > 0$. $\dfrac{1}{x - 1} = y \iff x = 1 + \dfrac{1}{y}$, et $1 + \dfrac{1}{y} > 1$.</p><p>'
                            r'Donc $f$ est bijective et $f^{-1}(y) = 1 + \dfrac{1}{y}$.',
        'piege': r'Confondre $f^{-1}(x)$ et $\dfrac{1}{f(x)}$.',
        'sur_le_site': [q(1307, 'ensembles-1sm-benyouness-ex6-b3'), q(1207, 'ds2-1sm-2020-benyouness-b23'),
                        q(1207, 'ds2-1sm-2020-benyouness-b22-2')],
    },
    {
        'slug': '1sm-inclusion-ensemble', 'chapitre': EA,
        'type_question': 'Inclusion d’ensembles', 'technique': 'Prendre un élément quelconque',
        'titre': r'Montrer que $E \subset \left[0, \dfrac{1}{2}\right]$',
        'resume': r'Prends un élément quelconque de $E$ (sous sa forme générale) et montre qu’il est dans l’autre ensemble.',
        'signaux': [r'« Montrer que $E \subset F$ », « a-t-on $E = F$ ? ».'],
        'pourquoi': r'$E \subset F$ veut dire : tout élément de $E$ est dans $F$. On travaille sur un élément '
                    r'« générique » $x = \dfrac{\sqrt{t}}{1 + t}$ : ce qu’on prouve pour lui vaut pour tous. Pour une égalité, deux inclusions.',
        'methode': [r'Écrire : « Soit $x \in E$ ; il existe $t$ tel que $x = \ldots$ ».',
                    r'Montrer que $x$ vérifie la condition de $F$ (encadrement, signe…).',
                    r'Égalité $E = F$ : montrer aussi $F \subset E$, ou un contre-exemple pour dire non.'],
        'exemple_enonce': r'$E = \left\{\dfrac{t}{t^2 + 1} \mid t \geq 0\right\}$. Montrer que $E \subset \left[0, \dfrac{1}{2}\right]$.',
        'exemple_solution': r'Soit $x = \dfrac{t}{t^2 + 1}$ avec $t \geq 0$ : $x \geq 0$, et '
                            r'$\dfrac{1}{2} - x = \dfrac{(t - 1)^2}{2(t^2 + 1)} \geq 0$.</p><p>Donc $x \in \left[0, \dfrac{1}{2}\right]$ et $E \subset \left[0, \dfrac{1}{2}\right]$.',
        'piege': 'Vérifier seulement quelques éléments de $E$ : il faut un élément quelconque.',
        'sur_le_site': [q(1304, 'ensembles-1sm-benyouness-ex3-b2'), q(1302, 'ensembles-1sm-benyouness-ex1-b3')],
    },

    # ───────────────────────────── Généralités sur les fonctions
    {
        'slug': '1sm-fonction-bornee', 'chapitre': GF,
        'type_question': 'Fonction majorée, minorée, bornée', 'technique': 'Différence et signe',
        'titre': r'Montrer que $\dfrac{1}{3} \leq f(x) \leq 3$',
        'resume': r'Étudie le signe de $f(x) - 3$ et de $f(x) - \dfrac{1}{3}$.',
        'signaux': [r'« Montrer que $f$ est majorée par $\ldots$ », « bornée », « $1$ est-il un maximum ? ».'],
        'pourquoi': r'$f(x) \leq M$ $\iff$ $f(x) - M \leq 0$ : une différence se met au même dénominateur et son signe '
                    r'se lit (souvent un carré). Pour un maximum, il faut en plus une valeur où $f(x) = M$.',
        'methode': [r'Calculer $f(x) - M$ et réduire au même dénominateur.',
                    r'Montrer que c’est $\leq 0$ (carré, produit de signes connus).',
                    r'Maximum : trouver $x_0$ avec $f(x_0) = M$ ; sinon, $M$ est seulement un majorant.'],
        'exemple_enonce': r'$f(x) = \dfrac{x}{x^2 + 4}$. Montrer que $f$ est majorée par $\dfrac{1}{4}$ ; est-ce un maximum ?',
        'exemple_solution': r'$\dfrac{1}{4} - f(x) = \dfrac{x^2 - 4x + 4}{4(x^2 + 4)} = \dfrac{(x - 2)^2}{4(x^2 + 4)} \geq 0$.</p><p>'
                            r'Et $f(2) = \dfrac{1}{4}$. Donc $\dfrac{1}{4}$ est le maximum de $f$.',
        'piege': 'Confondre majorant et maximum : le maximum doit être atteint.',
        'sur_le_site': [q(1135, 'ds2-1sm-fidni-2026-b-b6'), q(431, 'ds2-1sm-2014-b10-1'), q(431, 'ds2-1sm-2014-b10-2')],
    },
    {
        'slug': '1sm-monotonie-composee', 'chapitre': GF,
        'type_question': 'Variations d’une fonction composée', 'technique': 'Monotonie de g ∘ f',
        'titre': r'Trouver les variations de $h = g \circ f$ sans dérivée',
        'resume': r'Même sens pour $f$ et $g$ : $h$ croissante ; sens contraires : $h$ décroissante.',
        'signaux': [r'« On pose $h = g \circ f$ », « étudier les variations de $h$ sur $[2, 4]$ et $[4, +\infty[$ ».'],
        'pourquoi': r'Si $f$ conserve l’ordre et $g$ aussi, $g(f(x))$ le conserve. Si l’un l’inverse, l’ordre est inversé '
                    r'une fois. Il faut seulement que $f$ envoie l’intervalle dans un intervalle où $g$ est monotone.',
        'methode': [r'Découper : sur $I$, $f$ est monotone ; calculer $f(I)$.',
                    r'Vérifier que $g$ est monotone sur $f(I)$ (d’où les intervalles proposés).',
                    r'Conclure avec la règle des signes : $+ \times + = +$, $+ \times - = -$, $- \times - = +$.'],
        'exemple_enonce': r'$h(x) = \sqrt{x^2 - 4}$ sur $[2, +\infty[$. Variations de $h$ ?',
        'exemple_solution': r'$h = g \circ f$ avec $f(x) = x^2 - 4$, croissante sur $[2, +\infty[$, et $f([2, +\infty[) = [0, +\infty[$.</p><p>'
                            r'$g(t) = \sqrt{t}$ est croissante sur $[0, +\infty[$. Donc $h$ est croissante sur $[2, +\infty[$.',
        'piege': r'Oublier de vérifier que $f(I)$ est dans l’intervalle où $g$ est monotone.',
        'sur_le_site': [q(1135, 'ds2-1sm-fidni-2026-b-b15-2'), q(1222, 'ds2-1sm-fidni-2026-b11-2'), q(1324, 'ds3-1sm-2021-01-b7')],
    },
    {
        'slug': '1sm-position-relative', 'chapitre': GF,
        'type_question': 'Position relative de deux courbes', 'technique': 'Signe de f − g',
        'titre': r'Savoir si $(C_f)$ est au-dessus de $(C_g)$',
        'resume': r'Étudie le signe de $f(x) - g(x)$ ; graphiquement, lis où une courbe est au-dessus de l’autre.',
        'signaux': [r'« Étudier la position relative de $(C_f)$ et $(C_g)$ », « résoudre graphiquement $f(x) \leq g(x)$ ».'],
        'pourquoi': r'$(C_f)$ est au-dessus de $(C_g)$ exactement là où $f(x) \geq g(x)$. Les points d’intersection '
                    r'sont les solutions de $f(x) = g(x)$.',
        'methode': [r'Calculer $f(x) - g(x)$ et le factoriser.',
                    'Tableau de signes : $+$ = $(C_f)$ au-dessus, $-$ = au-dessous, $0$ = point commun.',
                    'Graphiquement : lire les abscisses des points d’intersection, puis les intervalles où la bonne courbe est au-dessus.'],
        'exemple_enonce': r'Position de $(C_f)$ : $y = x^2$ et $(C_g)$ : $y = x + 2$.',
        'exemple_solution': r'$f(x) - g(x) = x^2 - x - 2 = (x + 1)(x - 2)$.</p><p>'
                            r'$(C_f)$ est au-dessus sur $]-\infty, -1[ \cup ]2, +\infty[$, au-dessous sur $]-1, 2[$, et elles se coupent en $x = -1$ et $x = 2$.',
        'piege': 'Comparer les deux expressions en un seul point : la position peut changer.',
        'sur_le_site': [q(431, 'ds2-1sm-2014-b22-2'), q(1222, 'ds2-1sm-fidni-2026-b9'), q(1135, 'ds2-1sm-fidni-2026-b-b14')],
    },
    {
        'slug': '1sm-periodique', 'chapitre': GF,
        'type_question': 'Fonction périodique', 'technique': r'f(x + T) = f(x)',
        'titre': r'Montrer que $f(x + 1) = f(x)$, puis tracer la courbe',
        'resume': r'Une fonction de période $T$ se trace sur un intervalle de longueur $T$, puis on recopie par translation.',
        'signaux': [r'Partie entière $E(x)$, $x - E(x)$, ou « montrer que $f(x + 1) = f(x)$ ».'],
        'pourquoi': r'$E(x + 1) = E(x) + 1$ : dans $x - E(x)$, le $+1$ disparaît. Une fois la périodicité prouvée, '
                    r'un seul morceau de courbe suffit, recopié tous les $T$.',
        'methode': [r'Calculer $f(x + T)$ avec $E(x + n) = E(x) + n$ (si $n \in \mathbb{Z}$).',
                    r'Constater $f(x + T) = f(x)$.',
                    r'Tracer sur $[0, T[$ (où $E(x)$ est constant), puis translater de $T\vec{i}$.'],
        'exemple_enonce': r'$f(x) = x - E(x)$. Montrer que $f$ est périodique de période $1$.',
        'exemple_solution': r'$f(x + 1) = x + 1 - E(x + 1) = x + 1 - E(x) - 1 = f(x)$.</p><p>Donc $f$ est périodique de période $1$ '
                            r'(et $f(x) = x$ sur $[0, 1[$ : des segments répétés).',
        'piege': r'Écrire $E(x + 1) = E(x)$ ou $E(2x) = 2E(x)$ : c’est faux.',
        'sur_le_site': [q(431, 'ds2-1sm-2014-b17-1'), q(431, 'ds2-1sm-2014-b18')],
    },

    # ───────────────────────────── Suites numériques
    {
        'slug': '1sm-suite-auxiliaire', 'chapitre': SU,
        'type_question': r'Trouver u_n en fonction de n', 'technique': 'Suite auxiliaire géométrique ou arithmétique',
        'titre': r'Exprimer $u_n$ grâce à une suite $v_n$ donnée',
        'resume': r'Montre que $v_{n+1} = q\,v_n$ (ou $v_n + r$), écris $v_n$, puis reviens à $u_n$.',
        'signaux': [r'« Soit $v_n = \dfrac{u_n - 1}{u_n + 2}$. Montrer que $(v_n)$ est géométrique ».'],
        'pourquoi': r'La suite $(u_n)$ est récurrente et compliquée ; $(v_n)$ est choisie pour être géométrique ou '
                    r'arithmétique, donc on connaît sa formule. On l’inverse ensuite pour retrouver $u_n$.',
        'methode': [r'Calculer $v_{n+1}$ avec $u_{n+1}$, puis remplacer et simplifier.',
                    r'Faire apparaître $v_{n+1} = q\,v_n$ (géométrique) ou $v_{n+1} - v_n = r$ (arithmétique).',
                    r'Écrire $v_n = v_0 q^n$ (ou $v_0 + nr$).',
                    r'Isoler $u_n$ dans la définition de $v_n$.'],
        'exemple_enonce': r'$u_0 = 3$ et $u_{n+1} = \dfrac{1}{2}u_n + 1$. On pose $v_n = u_n - 2$. Exprimer $u_n$.',
        'exemple_solution': r'$v_{n+1} = \dfrac{1}{2}u_n + 1 - 2 = \dfrac{1}{2}(u_n - 2) = \dfrac{1}{2}v_n$ : géométrique, $v_0 = 1$.</p><p>'
                            r'$v_n = \left(\dfrac{1}{2}\right)^n$. Donc $u_n = 2 + \left(\dfrac{1}{2}\right)^n$.',
        'piege': r'Calculer $v_1/v_0$ et $v_2/v_1$ seulement : deux rapports égaux ne prouvent pas que la suite est géométrique.',
        'sur_le_site': [q(1324, 'ds3-1sm-2021-01-b17-1'), q(1324, 'ds3-1sm-2021-01-b11-1')],
    },
    {
        'slug': '1sm-monotonie-suite', 'chapitre': SU,
        'type_question': 'Sens de variation d’une suite', 'technique': r'Signe de u(n+1) − u(n)',
        'titre': r'Montrer qu’une suite est croissante',
        'resume': r'Calcule $u_{n+1} - u_n$ et utilise l’encadrement de $u_n$ déjà prouvé.',
        'signaux': [r'« Étudier la monotonie de $(u_n)$ », souvent après « montrer que $0 \leq u_n < 1$ ».'],
        'pourquoi': r'Le signe de la différence se lit souvent grâce à l’encadrement prouvé juste avant : c’est pour ça '
                    r'qu’il est demandé d’abord.',
        'methode': [r'Calculer $u_{n+1} - u_n$ avec la relation de récurrence et réduire au même dénominateur.',
                    r'Factoriser : le signe dépend de $u_n$ (par exemple $(1 - u_n)(u_n + 3)$).',
                    r'Utiliser l’encadrement de $u_n$ pour conclure.'],
        'exemple_enonce': r'$u_{n+1} = \dfrac{2u_n + 3}{u_n + 4}$ et $0 \leq u_n < 1$. Montrer que $(u_n)$ est croissante.',
        'exemple_solution': r'$u_{n+1} - u_n = \dfrac{2u_n + 3 - u_n^2 - 4u_n}{u_n + 4} = \dfrac{-(u_n - 1)(u_n + 3)}{u_n + 4}$.</p><p>'
                            r'Avec $0 \leq u_n < 1$ : $u_n - 1 < 0$, $u_n + 3 > 0$, $u_n + 4 > 0$, donc $u_{n+1} - u_n > 0$.</p><p>'
                            r'Donc $(u_n)$ est strictement croissante.',
        'piege': r'Comparer seulement $u_0$, $u_1$, $u_2$ : quelques termes ne donnent pas le sens de variation.',
        'sur_le_site': [q(1324, 'ds3-1sm-2021-01-b15'), q(1322, 'ds3-1sm-2017-01-b10'), q(1010, 'suites-1sm-fidni-ex05-b2')],
    },
    {
        'slug': '1sm-encadrer-recurrence', 'chapitre': SU,
        'type_question': r'Encadrer u_n', 'technique': 'Récurrence avec la croissance de f',
        'titre': r'Montrer que $0 \leq u_n < 1$ pour tout $n$',
        'resume': r'Si $u_{n+1} = f(u_n)$ avec $f$ croissante : de $0 \leq u_n < 1$ on tire $f(0) \leq u_{n+1} < f(1)$.',
        'signaux': [r'« Montrer par récurrence que $a \leq u_n < b$ » avec $u_{n+1} = f(u_n)$.'],
        'pourquoi': r'Une fonction croissante garde l’ordre : on applique $f$ à l’encadrement de $u_n$. Il reste à vérifier '
                    r'que $f(a)$ et $f(b)$ restent dans $[a, b]$.',
        'methode': [r'Initialisation : $u_0$ est dans l’intervalle.',
                    r'Hérédité : de $a \leq u_n < b$ et $f$ croissante, déduire $f(a) \leq u_{n+1} < f(b)$.',
                    r'Vérifier $f(a) \geq a$ et $f(b) \leq b$, puis conclure.'],
        'exemple_enonce': r'$u_0 = 0$, $u_{n+1} = \sqrt{u_n + 2}$. Montrer que $0 \leq u_n < 2$.',
        'exemple_solution': r'$u_0 = 0$. Si $0 \leq u_n < 2$ : $2 \leq u_n + 2 < 4$, donc $\sqrt{2} \leq u_{n+1} < 2$.</p><p>'
                            r'Donc $0 \leq u_{n+1} < 2$, et par récurrence $0 \leq u_n < 2$ pour tout $n$.',
        'piege': r'Utiliser la croissance de $f$ sans l’avoir justifiée (tableau de variations, composée…).',
        'sur_le_site': [q(1324, 'ds3-1sm-2021-01-b14'), q(1010, 'suites-1sm-fidni-ex05-b2'), q(1321, 'ds3-1sm-2015-12-b18')],
    },
    {
        'slug': '1sm-somme-termes', 'chapitre': SU,
        'type_question': 'Calculer une somme', 'technique': 'Somme de termes consécutifs',
        'titre': r'Calculer $S_n = v_0 + v_1 + \cdots + v_n$',
        'resume': r'Géométrique : premier terme $\times \dfrac{1 - q^{\text{nombre de termes}}}{1 - q}$ ; arithmétique : nombre de termes $\times$ moyenne.',
        'signaux': [r'« Calculer $S_n$ en fonction de $n$ » après avoir montré que $(v_n)$ est géométrique ou arithmétique.'],
        'pourquoi': 'Ces deux formules évitent d’additionner terme à terme. Le plus sûr est de compter les termes, '
                    r'pas de retenir « $n$ » ou « $n + 1$ ».',
        'methode': [r'Identifier le premier terme de la somme et le nombre de termes (de $v_p$ à $v_n$ : $n - p + 1$ termes).',
                    r'Géométrique ($q \neq 1$) : $S = \text{premier} \times \dfrac{1 - q^{N}}{1 - q}$. Arithmétique : $S = N \times \dfrac{\text{premier} + \text{dernier}}{2}$.',
                    r'Revenir à $u_n$ si la somme porte sur $u_k$ (par exemple $u_k = v_k + 2$).'],
        'exemple_enonce': r'$v_n = 3 \times 2^n$. Calculer $S_n = v_0 + v_1 + \cdots + v_n$.',
        'exemple_solution': r'$n + 1$ termes, premier terme $3$, raison $2$.</p><p>Donc $S_n = 3 \times \dfrac{1 - 2^{n+1}}{1 - 2} = 3(2^{n+1} - 1)$.',
        'piege': r'Se tromper d’une unité dans le nombre de termes ($v_0$ à $v_n$ : $n + 1$ termes).',
        'sur_le_site': [q(1324, 'ds3-1sm-2021-01-b11-2')],
    },

    # ───────────────────────────── Limites
    {
        'slug': '1sm-limite-factoriser-0-0', 'chapitre': LI,
        'type_question': r'Forme indéterminée 0/0', 'technique': 'Factoriser par (x − a)',
        'titre': r'Calculer $\lim\limits_{x \to 2} \dfrac{x^3 - 8}{x^2 - x - 2}$',
        'resume': r'Numérateur et dénominateur s’annulent en $a$ : factorise les deux par $(x - a)$ et simplifie.',
        'signaux': [r'Quotient de polynômes en un point $a$ qui donne « $\dfrac{0}{0}$ ».'],
        'pourquoi': r'Si un polynôme s’annule en $a$, il se factorise par $(x - a)$. Ce facteur commun se simplifie et '
                    r'la forme indéterminée disparaît.',
        'methode': [r'Vérifier que numérateur et dénominateur valent $0$ en $a$.',
                    r'Factoriser chacun par $(x - a)$ (identité remarquable, division, ou racines du trinôme).',
                    r'Simplifier par $(x - a)$, puis remplacer $x$ par $a$.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to 1} \dfrac{x^2 + x - 2}{x^2 - 1}$.',
        'exemple_solution': r'$\dfrac{x^2 + x - 2}{x^2 - 1} = \dfrac{(x - 1)(x + 2)}{(x - 1)(x + 1)} = \dfrac{x + 2}{x + 1}$ pour $x \neq \pm 1$.</p><p>'
                            r'Donc $\lim\limits_{x \to 1} \dfrac{x^2 + x - 2}{x^2 - 1} = \dfrac{3}{2}$.',
        'piege': r'Écrire « $\dfrac{0}{0} = 0$ » ou « $= 1$ » : c’est une forme indéterminée, il faut transformer.',
        'sur_le_site': [q(1001, 'limites-1sm-fidni-ex21-b2-2'), q(1001, 'limites-1sm-fidni-ex21-b2-1')],
    },
    {
        'slug': '1sm-limite-conjuguee', 'chapitre': LI,
        'type_question': r'Forme indéterminée avec une racine', 'technique': 'Expression conjuguée',
        'titre': r'Calculer $\lim\limits_{x \to +\infty} \left(\sqrt{x + 1} - \sqrt{x}\right)$',
        'resume': r'Multiplie et divise par la conjuguée : $\sqrt{A} - \sqrt{B} = \dfrac{A - B}{\sqrt{A} + \sqrt{B}}$.',
        'signaux': [r'« $\infty - \infty$ » avec des racines, ou « $\dfrac{0}{0}$ » avec $\sqrt{\ldots} - 1$.'],
        'pourquoi': r'La différence de deux racines est indéterminée ; leur somme ne l’est pas. La conjuguée transforme '
                    r'la différence en un quotient dont le dénominateur est une somme.',
        'methode': [r'Écrire $\sqrt{A} - \sqrt{B} = \dfrac{(\sqrt{A} - \sqrt{B})(\sqrt{A} + \sqrt{B})}{\sqrt{A} + \sqrt{B}} = \dfrac{A - B}{\sqrt{A} + \sqrt{B}}$.',
                    r'Simplifier $A - B$ (les grands termes s’annulent).',
                    'Calculer la limite du nouveau quotient.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to 0} \dfrac{\sqrt{x + 4} - 2}{x}$.',
        'exemple_solution': r'$\dfrac{\sqrt{x + 4} - 2}{x} = \dfrac{x + 4 - 4}{x(\sqrt{x + 4} + 2)} = \dfrac{1}{\sqrt{x + 4} + 2}$.</p><p>'
                            r'Donc la limite vaut $\dfrac{1}{4}$.',
        'piege': r'Écrire $\sqrt{x + 1} - \sqrt{x} = \sqrt{1} = 1$ : la racine d’une différence n’est pas la différence des racines.',
        'sur_le_site': [q(1004, 'limites-1sm-fidni-ex24-b1'), q(1005, 'limites-1sm-fidni-ex25-b3'), q(1004, 'limites-1sm-fidni-ex24-b2')],
    },
    {
        'slug': '1sm-limite-trigo', 'chapitre': LI,
        'type_question': 'Limite avec sin, cos, tan', 'technique': r'sin x / x → 1 et changement de variable',
        'titre': r'Calculer $\lim\limits_{x \to \pi} \dfrac{\sin x}{x - \pi}$',
        'resume': r'Pose $t = x - \pi$ pour te ramener en $0$, puis utilise $\dfrac{\sin t}{t} \to 1$, $\dfrac{1 - \cos t}{t^2} \to \dfrac{1}{2}$.',
        'signaux': [r'Une limite trigonométrique en un point autre que $0$ ($\pi$, $\dfrac{\pi}{2}$…).'],
        'pourquoi': r'Les limites usuelles sont connues en $0$. Le changement de variable $t = x - a$ y ramène, et les '
                    r'angles associés ($\sin(\pi + t) = -\sin t$) simplifient.',
        'methode': [r'Poser $t = x - a$ : $x \to a$ donne $t \to 0$.',
                    r'Réécrire avec les angles associés : $\sin(t + \pi) = -\sin t$, $\cos\left(t + \frac{\pi}{2}\right) = -\sin t$…',
                    r'Faire apparaître $\dfrac{\sin t}{t}$, $\dfrac{\tan t}{t}$ ou $\dfrac{1 - \cos t}{t^2}$.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to 0} \dfrac{\sin 3x}{x}$.',
        'exemple_solution': r'$\dfrac{\sin 3x}{x} = 3 \times \dfrac{\sin 3x}{3x}$, et $\dfrac{\sin t}{t} \to 1$ quand $t = 3x \to 0$.</p><p>'
                            r'Donc la limite vaut $3$.',
        'piege': r'Utiliser $\dfrac{\sin x}{x} \to 1$ quand $x \to \pi$ : cette limite n’est vraie qu’en $0$.',
        'sur_le_site': [q(1002, 'limites-1sm-fidni-ex22-b2'), q(1002, 'limites-1sm-fidni-ex22-b3'), q(1002, 'limites-1sm-fidni-ex22-b4')],
    },
    {
        'slug': '1sm-limite-gendarmes', 'chapitre': LI,
        'type_question': r'Limite avec E(x) ou une fonction bornée', 'technique': 'Théorème des gendarmes',
        'titre': r'Calculer $\lim\limits_{x \to +\infty} \dfrac{E(x)}{x}$',
        'resume': r'Encadre avec $x - 1 < E(x) \leq x$ (ou $-1 \leq \sin x \leq 1$), puis passe à la limite.',
        'signaux': [r'Partie entière $E(\ldots)$, $\sin x$ ou $\cos x$ en $+\infty$.'],
        'pourquoi': r'$E(x)$ et $\sin x$ n’ont pas de formule de limite simple, mais on sait les encadrer. Si les deux bornes '
                    r'ont la même limite, la fonction coincée au milieu aussi.',
        'methode': [r'Partir de $x - 1 < E(x) \leq x$ (ou $-1 \leq \sin x \leq 1$).',
                    r'Transformer pour obtenir un encadrement de l’expression (diviser par $x > 0$…).',
                    'Vérifier que les deux bornes ont la même limite, puis conclure par les gendarmes.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} \dfrac{\sin x}{x}$.',
        'exemple_solution': r'Pour $x > 0$ : $-\dfrac{1}{x} \leq \dfrac{\sin x}{x} \leq \dfrac{1}{x}$, et $\pm\dfrac{1}{x} \to 0$.</p><p>'
                            r'Donc $\lim\limits_{x \to +\infty} \dfrac{\sin x}{x} = 0$.',
        'piege': r'Diviser l’encadrement par un nombre négatif sans changer le sens des inégalités.',
        'sur_le_site': [q(1003, 'limites-1sm-fidni-ex23-b2'), q(1003, 'limites-1sm-fidni-ex23-b3'), q(1003, 'limites-1sm-fidni-ex23-b4')],
    },

    # ───────────────────────────── Barycentre
    {
        'slug': '1sm-reduire-somme-ponderee', 'chapitre': BA,
        'type_question': r'Ensemble des points M avec une norme', 'technique': 'Réduction par le barycentre',
        'titre': r'Trouver l’ensemble des $M$ tels que $\left\|\overrightarrow{MA} + 2\overrightarrow{MB}\right\| = 6$',
        'resume': r'$\alpha\overrightarrow{MA} + \beta\overrightarrow{MB} = (\alpha + \beta)\overrightarrow{MG}$ avec $G$ barycentre : la condition porte alors sur $MG$.',
        'signaux': [r'Une somme $\alpha\overrightarrow{MA} + \beta\overrightarrow{MB} + \ldots$ avec $\alpha + \beta + \ldots \neq 0$.',
                    r'« Déterminer l’ensemble des points $M$ du plan tels que… ».'],
        'pourquoi': r'Le point $M$ apparaît plusieurs fois ; avec le barycentre $G$, il n’apparaît plus qu’une fois. '
                    r'$\|\ldots\| = k$ devient $MG = r$ (un cercle) et $\|\ldots\| = \|\ldots\|$ devient $MG = MH$ (une médiatrice).',
        'methode': [r'Vérifier que la somme des coefficients est non nulle et introduire $G$ barycentre.',
                    r'Remplacer : $\left\|\alpha\overrightarrow{MA} + \beta\overrightarrow{MB}\right\| = |\alpha + \beta| \times MG$.',
                    r'$MG = r$ : cercle de centre $G$ et de rayon $r$. $MG = MH$ : médiatrice de $[GH]$.'],
        'exemple_enonce': r'Ensemble des $M$ tels que $\left\|\overrightarrow{MA} + 2\overrightarrow{MB}\right\| = 6$.',
        'exemple_solution': r'Soit $G = \operatorname{bar}\{(A, 1), (B, 2)\}$ : $\overrightarrow{MA} + 2\overrightarrow{MB} = 3\overrightarrow{MG}$.</p><p>'
                            r'La condition devient $3MG = 6$, soit $MG = 2$.</p><p>Donc l’ensemble est le cercle de centre $G$ et de rayon $2$.',
        'piege': r'Oublier le facteur $\alpha + \beta$ : $\left\|\overrightarrow{MA} + 2\overrightarrow{MB}\right\| = 3MG$, pas $MG$.',
        'sur_le_site': [q(1326, 'ds3-1sm-2025-b21'), q(1325, 'ds3-1sm-2024-b19'), q(1323, 'ds3-1sm-2022-12-b9')],
    },
    {
        'slug': '1sm-barycentre-associativite', 'chapitre': BA,
        'type_question': 'Montrer qu’un point est un barycentre', 'technique': 'Associativité',
        'titre': r'Montrer que $J$ est le milieu de $[IC]$ ou un barycentre de trois points',
        'resume': 'Remplace deux points par leur barycentre partiel (avec la somme de leurs coefficients).',
        'signaux': [r'$G = \operatorname{bar}\{(A, 1), (B, 1), (C, 2)\}$ et $I$ milieu de $[AB]$ : que dire de $G$, $I$, $C$ ?'],
        'pourquoi': r'Le barycentre ne change pas si on remplace un groupe de points par leur barycentre affecté de la '
                    r'somme de leurs coefficients. Trois points deviennent deux : alignements et milieux se lisent tout de suite.',
        'methode': [r'Repérer un groupe de points dont on connaît le barycentre partiel ($I$ = milieu de $[AB]$, coefficient $1 + 1 = 2$).',
                    r'Écrire $G = \operatorname{bar}\{(I, 2), (C, 2)\}$.',
                    r'Conclure : $G$ milieu de $[IC]$, donc $G$, $I$, $C$ alignés.'],
        'exemple_enonce': r'$G = \operatorname{bar}\{(A, 1), (B, 1), (C, 1)\}$ et $I$ milieu de $[BC]$. Situer $G$ sur $[AI]$.',
        'exemple_solution': r'$I = \operatorname{bar}\{(B, 1), (C, 1)\}$, donc $G = \operatorname{bar}\{(A, 1), (I, 2)\}$.</p><p>'
                            r'Alors $\overrightarrow{AG} = \dfrac{2}{3}\overrightarrow{AI}$ : $G$ est aux deux tiers de $[AI]$ en partant de $A$.',
        'piege': r'Oublier d’affecter le barycentre partiel de la somme des coefficients ($I$ avec $2$, pas $1$).',
        'sur_le_site': [q(1326, 'ds3-1sm-2025-b19'), q(1326, 'ds3-1sm-2025-b20'), q(1325, 'ds3-1sm-2024-b17')],
    },
    {
        'slug': '1sm-barycentre-identifier', 'chapitre': BA,
        'type_question': 'Reconnaître un barycentre', 'technique': 'Relation vectorielle',
        'titre': r'Montrer que $D$ est le barycentre de $(A, 1)$, $(B, -1)$, $(C, 1)$',
        'resume': r'Montre $\overrightarrow{DA} - \overrightarrow{DB} + \overrightarrow{DC} = \vec{0}$ avec Chasles.',
        'signaux': [r'Un point défini par une égalité vectorielle ($\overrightarrow{AD} = \overrightarrow{BC}$…) et des coefficients proposés.'],
        'pourquoi': r'$G = \operatorname{bar}\{(A, a), (B, b), (C, c)\}$ veut dire $a\overrightarrow{GA} + b\overrightarrow{GB} + c\overrightarrow{GC} = \vec{0}$ '
                    r'(avec $a + b + c \neq 0$). Il suffit de vérifier cette égalité.',
        'methode': [r'Écrire la somme $a\overrightarrow{DA} + b\overrightarrow{DB} + c\overrightarrow{DC}$.',
                    r'Utiliser la définition de $D$ et Chasles pour la réduire à $\vec{0}$.',
                    r'Vérifier $a + b + c \neq 0$ et conclure.'],
        'exemple_enonce': r'$ABCD$ est un parallélogramme. Montrer que $D = \operatorname{bar}\{(A, 1), (B, -1), (C, 1)\}$.',
        'exemple_solution': r'$\overrightarrow{DA} - \overrightarrow{DB} + \overrightarrow{DC} = \overrightarrow{DA} + \overrightarrow{BD} + \overrightarrow{DC} = \overrightarrow{BA} + \overrightarrow{DC}$.</p><p>'
                            r'Or $\overrightarrow{DC} = \overrightarrow{AB}$ (parallélogramme), donc la somme est $\vec{0}$, et $1 - 1 + 1 \neq 0$.</p><p>'
                            r'Donc $D = \operatorname{bar}\{(A, 1), (B, -1), (C, 1)\}$.',
        'piege': r'Oublier la condition « somme des coefficients non nulle ».',
        'sur_le_site': [q(1325, 'ds3-1sm-2024-b16'), q(1325, 'ds3-1sm-2024-b17')],
    },
]
