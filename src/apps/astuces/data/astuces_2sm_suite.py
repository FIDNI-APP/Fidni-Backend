"""Astuces de 2ème Bac SM, suite (30/11/2026) : primitives, logarithme, exponentielle, nombres complexes — les chapitres
du site qui n'en avaient pas encore. Choisies à partir des questions du site (séries, devoirs, sujets de Bac).

Même niveau que astuces_2sm.py : `charger_astuces` charge les deux fichiers ensemble (un fichier ne dépublie pas l'autre).
"""
NIVEAU = '2ème Bac SM'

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
    # ───────────────────────────── Primitives
    {
        'slug': '2sm-primitive-forme-u-prime', 'chapitre': PR,
        'type_question': 'Trouver une primitive', 'technique': r'Reconnaître u′ × (fonction de u)',
        'titre': r'Trouver une primitive de $\dfrac{x}{(1 + x^2)^2}$ ou de $\dfrac{\sin 2x}{(1 + \cos^2 x)^2}$',
        'resume': r'Cherche $u$ dont la dérivée apparaît en facteur : $u’u^n$, $\dfrac{u’}{u^2}$, $\dfrac{u’}{\sqrt{u}}$, $u’\cos u$…',
        'signaux': [r'Un quotient ou un produit où un morceau ressemble à la dérivée d’un autre ($2x$ et $1 + x^2$, $\sin 2x$ et $\cos^2 x$).'],
        'pourquoi': r'La dérivée d’une composée est $u’ \times f’(u)$. Si l’on voit $u’ \times g(u)$, une primitive est $G(u)$, '
                    r'avec $G$ primitive de $g$. Il manque souvent juste une constante multiplicative.',
        'methode': [r'Choisir $u$ (l’expression « à l’intérieur ») et calculer $u’$.',
                    r'Ajuster la constante : $x = \dfrac{1}{2}(1 + x^2)’$, $\sin 2x = -(\cos^2 x)’$.',
                    r'Appliquer : $u’u^n \to \dfrac{u^{n+1}}{n + 1}$ ($n \neq -1$), $\dfrac{u’}{\sqrt{u}} \to 2\sqrt{u}$, $u’\cos u \to \sin u$, $\dfrac{u’}{1 + u^2} \to \arctan u$.',
                    'Vérifier en dérivant.'],
        'exemple_enonce': r'Trouver une primitive de $f(x) = \dfrac{x}{\sqrt{x^2 + 3}}$ sur $\mathbb{R}$.',
        'exemple_solution': r'Avec $u = x^2 + 3$ : $u’ = 2x$, donc $f(x) = \dfrac{1}{2} \times \dfrac{u’}{\sqrt{u}}$.</p><p>'
                            r'Donc $F(x) = \sqrt{x^2 + 3}$ est une primitive de $f$ sur $\mathbb{R}$.',
        'piege': r'Oublier le facteur d’ajustement ($\dfrac{1}{2}$, $-1$) : la dérivée de ta primitive ne redonne pas $f$.',
        'sur_le_site': [q(950, 'primitives-2sm-fidni-ex19-b4'), q(946, 'primitives-2sm-fidni-ex15-b1'), q(946, 'primitives-2sm-fidni-ex15-b3'),
                        q(945, 'primitives-2sm-fidni-ex14-b1-3', 'avec arc tangente')],
    },
    {
        'slug': '2sm-primitive-valeur', 'chapitre': PR,
        'type_question': 'La primitive qui vérifie une condition', 'technique': 'Déterminer la constante',
        'titre': r'Trouver LA primitive qui s’annule en $\dfrac{\pi}{2}$',
        'resume': r'Toutes les primitives sont $F + c$ : la condition donne $c$.',
        'signaux': [r'« La primitive $F$ de $f$ telle que $F(a) = b$ », « qui s’annule en… », « telle que $\lim F = 0$ ».'],
        'pourquoi': r'Sur un intervalle, deux primitives diffèrent d’une constante. Une seule condition fixe cette constante : '
                    r'd’où « la » primitive.',
        'methode': [r'Trouver une primitive $G$.', r'Écrire $F(x) = G(x) + c$.',
                    r'Utiliser la condition ($F(a) = b$, ou une limite) pour calculer $c$.'],
        'exemple_enonce': r'Trouver la primitive $F$ de $f(x) = \cos x - 2x$ sur $\mathbb{R}$ telle que $F(0) = 3$.',
        'exemple_solution': r'$F(x) = \sin x - x^2 + c$ et $F(0) = c = 3$.</p><p>Donc $F(x) = \sin x - x^2 + 3$.',
        'piege': 'Oublier la constante et donner une primitive quelconque.',
        'sur_le_site': [q(946, 'primitives-2sm-fidni-ex15-b2'), q(949, 'primitives-2sm-fidni-ex18-b3')],
    },
    {
        'slug': '2sm-fonction-constante-derivee', 'chapitre': PR,
        'type_question': 'Montrer qu’une fonction est constante', 'technique': 'Dérivée nulle sur un intervalle',
        'titre': r'Montrer que $F(x) + F\left(\dfrac{1}{x}\right)$ est constante',
        'resume': r'Dérive : si la dérivée est nulle sur un INTERVALLE, la fonction y est constante ; calcule-la en un point simple.',
        'signaux': [r'« Montrer que $G$ est constante », « en déduire la valeur de $\arctan x + \arctan\dfrac{1}{x}$ ».'],
        'pourquoi': r'Une fonction de dérivée nulle sur un intervalle est constante. On évite ainsi de calculer $F$ : '
                    r'la valeur se lit en un point bien choisi ($x = 1$).',
        'methode': [r'Dériver (formule des composées pour $F\left(\dfrac{1}{x}\right)$ : $-\dfrac{1}{x^2}F’\left(\dfrac{1}{x}\right)$).',
                    'Simplifier jusqu’à $0$.',
                    r'Évaluer en un point simple de l’intervalle pour trouver la constante.'],
        'exemple_enonce': r'Montrer que pour $x > 0$ : $\arctan x + \arctan\dfrac{1}{x} = \dfrac{\pi}{2}$.',
        'exemple_solution': r'$G’(x) = \dfrac{1}{1 + x^2} - \dfrac{1}{x^2} \times \dfrac{1}{1 + \frac{1}{x^2}} = \dfrac{1}{1 + x^2} - \dfrac{1}{x^2 + 1} = 0$ sur $]0, +\infty[$.</p><p>'
                            r'$G$ est constante, égale à $G(1) = 2\arctan 1 = \dfrac{\pi}{2}$.',
        'piege': r'Conclure « constante » sur $\mathbb{R}^*$ : ce n’est pas un intervalle, la constante peut changer de part et d’autre de $0$.',
        'sur_le_site': [q(951, 'primitives-2sm-fidni-ex20-b2'), q(951, 'primitives-2sm-fidni-ex20-b5')],
    },

    # ───────────────────────────── Logarithme
    {
        'slug': '2sm-ln-equation-domaine', 'chapitre': LN,
        'type_question': 'Équation ou inéquation avec ln', 'technique': 'Domaine puis ln strictement croissante',
        'titre': r'Résoudre $\ln(2x + 1) \leq \ln(x + 3)$',
        'resume': r'D’abord le domaine (tout ce qui est dans un $\ln$ doit être $> 0$), puis $\ln a \leq \ln b \iff a \leq b$.',
        'signaux': [r'Plusieurs $\ln$ ou $\log$ dans une équation ou une inéquation.'],
        'pourquoi': r'$\ln$ n’existe que pour des nombres $> 0$ : une solution hors domaine est fausse. Ensuite $\ln$ est '
                    r'strictement croissante, donc on peut « enlever les $\ln$ » sans changer le sens.',
        'methode': ['Écrire les conditions d’existence et en déduire l’intervalle de travail.',
                    r'Regrouper : $\ln a + \ln b = \ln(ab)$, $1 = \ln e$ (ou $\log 10$).',
                    r'Remplacer $\ln A \leq \ln B$ par $A \leq B$, résoudre, puis garder les solutions du domaine.'],
        'exemple_enonce': r'Résoudre $\ln x + \ln(x - 1) = \ln 2$.',
        'exemple_solution': r'Domaine : $x > 1$. L’équation devient $\ln(x(x - 1)) = \ln 2$, soit $x^2 - x - 2 = 0$ : $x = 2$ ou $x = -1$.</p><p>'
                            r'Seul $2 > 1$. Donc $S = \{2\}$.',
        'piege': r'Garder $x = -1$ : il vérifie $x^2 - x - 2 = 0$ mais $\ln(-1)$ n’existe pas.',
        'sur_le_site': [q(952, 'ln-2sm-fidni-ex01-b3'), q(956, 'ln-2sm-fidni-ex05-b1'), q(956, 'ln-2sm-fidni-ex05-b3')],
    },
    {
        'slug': '2sm-ln-croissances-comparees', 'chapitre': LN,
        'type_question': 'Limite avec ln en 0 ou en +∞', 'technique': 'Croissances comparées et changement de variable',
        'titre': r'Calculer $\lim\limits_{x \to 0^+} \dfrac{\ln x}{\sqrt{x}}$ ou $\lim\limits_{x \to +\infty} \dfrac{\ln x}{\sqrt{x}}$',
        'resume': r'Ramène-toi à $\dfrac{\ln t}{t} \to 0$ ($+\infty$) ou $t\ln t \to 0$ ($0^+$) avec $t = \sqrt{x}$, $t = x^n$…',
        'signaux': [r'$\ln x$ face à une puissance de $x$, en $+\infty$ ou en $0^+$ : forme « $\dfrac{\infty}{\infty}$ » ou « $0 \times \infty$ ».'],
        'pourquoi': r'Les puissances de $x$ l’emportent sur $\ln x$. Les limites de référence sont en $x$ seul ; '
                    r'un changement de variable ($\ln x = 2\ln\sqrt{x}$) y ramène.',
        'methode': [r'Repérer la forme indéterminée.',
                    r'Écrire $\ln x = n\ln\left(x^{1/n}\right)$ pour faire apparaître $\dfrac{\ln t}{t}$ ou $t\ln t$.',
                    r'Utiliser $\lim\limits_{t \to +\infty} \dfrac{\ln t}{t} = 0$, $\lim\limits_{t \to 0^+} t\ln t = 0$.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} \dfrac{\ln x}{\sqrt{x}}$.',
        'exemple_solution': r'$\dfrac{\ln x}{\sqrt{x}} = \dfrac{2\ln\sqrt{x}}{\sqrt{x}} = 2\dfrac{\ln t}{t}$ avec $t = \sqrt{x} \to +\infty$.</p><p>'
                            r'Donc la limite vaut $2 \times 0 = 0$.',
        'piege': r'En $0^+$, $\dfrac{\ln x}{\sqrt{x}}$ n’est pas une forme indéterminée : $-\infty$ divisé par $0^+$ donne $-\infty$.',
        'sur_le_site': [q(1188, 'ln-2sm-bac-2014-rattrapage-b2'), q(1187, 'ln-2sm-bac-2009-normale-b2-1', 'on pose x = tⁿ')],
    },
    {
        'slug': '2sm-ln-taux-en-1', 'chapitre': LN,
        'type_question': r'Limite de ln(x)/(x − 1) ou de ln(1 + x)/x', 'technique': 'Reconnaître un nombre dérivé',
        'titre': r'Calculer $\lim\limits_{x \to 1} \dfrac{\ln x}{x - 1}$',
        'resume': r'$\dfrac{\ln x - \ln 1}{x - 1}$ est un taux d’accroissement : sa limite vaut $\ln’(1) = 1$.',
        'signaux': [r'Un $\ln$ qui tend vers $0$ divisé par ce qui le fait tendre vers $0$ : $\dfrac{\ln(1 + u)}{u}$.'],
        'pourquoi': r'$\lim\limits_{x \to a} \dfrac{f(x) - f(a)}{x - a} = f’(a)$. Avec $f = \ln$ et $a = 1$ : $1$. D’où aussi '
                    r'$\lim\limits_{u \to 0} \dfrac{\ln(1 + u)}{u} = 1$.',
        'methode': [r'Faire apparaître $\dfrac{\ln(1 + u)}{u}$ avec $u \to 0$ (multiplier et diviser par $u$).',
                    r'Remplacer par $1$ et calculer le reste.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} x\ln\left(1 + \dfrac{2}{x}\right)$.',
        'exemple_solution': r'$x\ln\left(1 + \dfrac{2}{x}\right) = 2 \times \dfrac{\ln(1 + u)}{u}$ avec $u = \dfrac{2}{x} \to 0$.</p><p>'
                            r'Donc la limite vaut $2$.',
        'piege': r'Écrire $\ln(1 + u) \approx u$ sans justification : il faut la limite de référence.',
        'sur_le_site': [q(1132, 'ds3-2sm-2024-12-b3'), q(1132, 'ds3-2sm-2024-12-b8-1')],
    },
    {
        'slug': '2sm-ln-changement-variable', 'chapitre': LN,
        'type_question': r'Équation en ln x', 'technique': r'Poser X = ln x',
        'titre': r'Résoudre $2\ln x - (\ln x)^2 = 0$ et étudier le signe',
        'resume': r'Pose $X = \ln x$ : un trinôme en $X$, puis $x = e^X$.',
        'signaux': [r'$(\ln x)^2$ et $\ln x$ dans la même expression.'],
        'pourquoi': r'L’expression est un polynôme en $\ln x$. En $X$, on la factorise ou on utilise $\Delta$ ; '
                    r'le signe en $X$ donne le signe en $x$ car $\ln$ est croissante.',
        'methode': [r'Poser $X = \ln x$ (avec $x > 0$).', r'Résoudre ou factoriser en $X$.',
                    r'Revenir à $x$ : $\ln x = a \iff x = e^a$, et $\ln x < a \iff 0 < x < e^a$.'],
        'exemple_enonce': r'Résoudre $(\ln x)^2 - \ln x - 2 = 0$.',
        'exemple_solution': r'$X^2 - X - 2 = 0$ donne $X = 2$ ou $X = -1$.</p><p>Donc $x = e^2$ ou $x = e^{-1}$.',
        'piege': r'Confondre $(\ln x)^2$ et $\ln(x^2) = 2\ln x$.',
        'sur_le_site': [q(954, 'ln-2sm-fidni-ex03-b4')],
    },

    # ───────────────────────────── Exponentielle
    {
        'slug': '2sm-exp-croissances-comparees', 'chapitre': EX,
        'type_question': 'Limite avec l’exponentielle', 'technique': 'Factoriser par le terme dominant',
        'titre': r'Calculer $\lim\limits_{x \to +\infty} (x^2 - e^x)$ ou $\lim\limits_{x \to +\infty} \dfrac{x^3}{e^x - x - 1}$',
        'resume': r'L’exponentielle l’emporte : factorise par $e^x$ et utilise $\dfrac{x^n}{e^x} \to 0$.',
        'signaux': [r'$e^x$ face à une puissance de $x$, forme « $\infty - \infty$ » ou « $\dfrac{\infty}{\infty}$ ».'],
        'pourquoi': r'$\lim\limits_{x \to +\infty} \dfrac{e^x}{x^n} = +\infty$ : $e^x$ devient bien plus grand que $x^n$. En '
                    r'factorisant par $e^x$, tous les autres termes deviennent des $\dfrac{x^n}{e^x}$ qui tendent vers $0$.',
        'methode': [r'Factoriser par le terme le plus fort ($e^x$ en $+\infty$).',
                    r'Utiliser $\dfrac{x^n}{e^x} \to 0$ en $+\infty$ et $x^ne^x \to 0$ en $-\infty$.',
                    'Conclure avec les opérations sur les limites.'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to +\infty} (e^x - x^3)$.',
        'exemple_solution': r'$e^x - x^3 = e^x\left(1 - \dfrac{x^3}{e^x}\right)$, et $\dfrac{x^3}{e^x} \to 0$.</p><p>Donc la limite vaut $+\infty$.',
        'piege': r'En $-\infty$, c’est l’inverse : $e^x \to 0$, et c’est la puissance de $x$ qui domine.',
        'sur_le_site': [q(1198, 'expo2-2sm-serie2-ex03-b3'), q(1211, 'exp-2sm-biof-ex1-b4'), q(1217, 'exp-2sm-biof-ex7-b2-1')],
    },
    {
        'slug': '2sm-exp-taux-en-0', 'chapitre': EX,
        'type_question': r'Limite de (e^x − 1)/x', 'technique': 'Reconnaître un nombre dérivé',
        'titre': r'Montrer que $g(x) = \dfrac{1 - e^{-x}}{x}$ est continue à droite en $0$',
        'resume': r'$\lim\limits_{u \to 0} \dfrac{e^u - 1}{u} = 1$ : c’est le nombre dérivé de $\exp$ en $0$.',
        'signaux': [r'$e^{\ldots} - 1$ divisé par quelque chose qui tend vers $0$.'],
        'pourquoi': r'$\dfrac{e^u - e^0}{u - 0}$ tend vers $\exp’(0) = 1$. On fait apparaître exactement cette forme, avec le '
                    r'même $u$ en haut et en bas.',
        'methode': [r'Identifier $u$ (ici $u = -x$) et écrire $\dfrac{1 - e^{-x}}{x} = \dfrac{e^{u} - 1}{u}$.',
                    r'Remplacer par $1$ et conclure (continuité : la limite doit valoir $g(0)$).'],
        'exemple_enonce': r'Calculer $\lim\limits_{x \to 0} \dfrac{e^{3x} - 1}{x}$.',
        'exemple_solution': r'$\dfrac{e^{3x} - 1}{x} = 3 \times \dfrac{e^{u} - 1}{u}$ avec $u = 3x \to 0$.</p><p>Donc la limite vaut $3$.',
        'piege': r'Oublier d’ajuster : $\dfrac{e^{3x} - 1}{x}$ ne tend pas vers $1$ mais vers $3$.',
        'sur_le_site': [q(1216, 'exp-2sm-biof-ex6-b2'), q(1204, 'expo2-2sm-serie2-ex09-b9')],
    },
    {
        'slug': '2sm-exp-poser-X', 'chapitre': EX,
        'type_question': r'Équation ou inéquation en e^x', 'technique': r'Poser X = e^x',
        'titre': r'Résoudre $e^{2x} - e^x - 2 \geq 0$',
        'resume': r'$e^{2x} = (e^x)^2$ : avec $X = e^x > 0$, c’est un trinôme.',
        'signaux': [r'$e^{2x}$ et $e^x$ ensemble.'],
        'pourquoi': r'L’expression est un trinôme en $e^x$. On le résout en $X$, on garde $X > 0$ (une exponentielle est '
                    r'strictement positive), puis $e^x = X \iff x = \ln X$.',
        'methode': [r'Poser $X = e^x$, avec $X > 0$.', r'Factoriser ou résoudre le trinôme en $X$.',
                    r'Revenir à $x$ avec $\ln$, en gardant seulement les $X > 0$.'],
        'exemple_enonce': r'Résoudre $e^{2x} - 5e^x + 6 = 0$.',
        'exemple_solution': r'$X^2 - 5X + 6 = 0$ donne $X = 2$ ou $X = 3$ (tous deux $> 0$).</p><p>Donc $x = \ln 2$ ou $x = \ln 3$.',
        'piege': r'Garder une valeur $X \leq 0$ : $e^x = -1$ n’a pas de solution.',
        'sur_le_site': [q(1197, 'expo2-2sm-serie2-ex02-b2'), q(1211, 'exp-2sm-biof-ex1-b3')],
    },
    {
        'slug': '2sm-exp-asymptote-oblique', 'chapitre': EX,
        'type_question': 'Branches infinies', 'technique': r'lim (f(x) − (ax + b)) = 0',
        'titre': r'Montrer que la droite $y = \dfrac{x}{n}$ est asymptote',
        'resume': r'Calcule $f(x) - (ax + b)$ : s’il tend vers $0$, c’est une asymptote ; son signe donne la position.',
        'signaux': [r'$f(x) = ax + b + (\text{terme qui tend vers } 0)$, comme $\dfrac{x}{n} - e^{-nx}$ en $+\infty$.'],
        'pourquoi': r'La courbe se rapproche de la droite exactement quand l’écart vertical tend vers $0$. Le même calcul '
                    r'donne la position relative (au-dessus si l’écart est positif).',
        'methode': [r'Isoler la partie affine $ax + b$ dans $f(x)$.',
                    r'Montrer que $f(x) - (ax + b) \to 0$ en $\pm\infty$ : asymptote oblique.',
                    r'Étudier le signe de $f(x) - (ax + b)$ pour la position.'],
        'exemple_enonce': r'$f(x) = x + 1 + e^{-x}$. Étudier la branche infinie en $+\infty$.',
        'exemple_solution': r'$f(x) - (x + 1) = e^{-x} \to 0$ en $+\infty$ : la droite $y = x + 1$ est asymptote.</p><p>'
                            r'Et $e^{-x} > 0$ : la courbe est au-dessus de la droite.',
        'piege': r'Conclure à une asymptote parce que $\dfrac{f(x)}{x} \to a$ : il faut aussi que $f(x) - ax$ ait une limite finie.',
        'sur_le_site': [q(1217, 'exp-2sm-biof-ex7-b2-2'), q(1202, 'expo2-2sm-serie2-ex07-b2-2'), q(1215, 'exp-2sm-biof-ex5-b4-2')],
    },

    # ───────────────────────────── Nombres complexes
    {
        'slug': '2sm-complexe-second-degre', 'chapitre': CX,
        'type_question': 'Équation du second degré dans ℂ', 'technique': 'Discriminant et racine carrée de Δ',
        'titre': r'Résoudre $Z^2 - (1 + 2i)Z - 1 + i = 0$',
        'resume': r'Calcule $\Delta$ puis un nombre $\delta$ tel que $\delta^2 = \Delta$ : $z = \dfrac{-b \pm \delta}{2a}$.',
        'signaux': [r'« Résoudre dans $\mathbb{C}$ » une équation $az^2 + bz + c = 0$, à coefficients réels ou complexes.'],
        'pourquoi': r'La formule $\dfrac{-b \pm \delta}{2a}$ marche dans $\mathbb{C}$ avec n’importe quel $\delta$ vérifiant '
                    r'$\delta^2 = \Delta$. Si $\Delta$ est réel négatif, $\delta = i\sqrt{-\Delta}$ ; sinon on cherche $\delta = x + iy$.',
        'methode': [r'Calculer $\Delta = b^2 - 4ac$.',
                    r'Trouver $\delta$ : si $\Delta < 0$, $\delta = i\sqrt{|\Delta|}$ ; si $\Delta$ est complexe, résoudre $(x + iy)^2 = \Delta$ '
                    r'($x^2 - y^2 = \operatorname{Re}\Delta$, $2xy = \operatorname{Im}\Delta$, et $x^2 + y^2 = |\Delta|$).',
                    r'Écrire $z_{1,2} = \dfrac{-b \pm \delta}{2a}$.'],
        'exemple_enonce': r'Résoudre $z^2 - 2z + 5 = 0$ dans $\mathbb{C}$.',
        'exemple_solution': r'$\Delta = 4 - 20 = -16 = (4i)^2$.</p><p>Donc $z = \dfrac{2 \pm 4i}{2}$ : $S = \{1 + 2i, 1 - 2i\}$.',
        'piege': r'Écrire $\sqrt{-16}$ : la racine carrée d’un négatif n’existe pas ; on écrit $(4i)^2 = -16$.',
        'sur_le_site': [q(926, 'complexes-2sm-sanaa-serie2-ex8-b1'), q(927, 'complexes-2sm-sanaa-serie2-ex9-b4-2'), q(921, 'complexes-2sm-sanaa-serie2-ex3-b2-2')],
    },
    {
        'slug': '2sm-complexe-nature-triangle', 'chapitre': CX,
        'type_question': 'Nature d’un triangle, alignement', 'technique': r'Calculer (c − a)/(b − a)',
        'titre': r'Montrer que $ABC$ est rectangle isocèle en $C$',
        'resume': r'Le quotient $\dfrac{a - c}{b - c}$ donne à la fois le rapport des longueurs (module) et l’angle (argument).',
        'signaux': [r'« Montrer que $ABC$ est rectangle / isocèle / équilatéral », « les points sont-ils alignés ? ».'],
        'pourquoi': r'$\left|\dfrac{a - c}{b - c}\right| = \dfrac{CA}{CB}$ et $\arg\dfrac{a - c}{b - c} = (\overrightarrow{CB}, \overrightarrow{CA})$. '
                    r'Un seul quotient dit tout : $i$ = rectangle isocèle, $e^{i\pi/3}$ = équilatéral, réel = alignés.',
        'methode': [r'Choisir le sommet $C$ concerné et calculer $\dfrac{a - c}{b - c}$ sous forme algébrique.',
                    r'Lire : $\pm i$ (rectangle isocèle), $e^{\pm i\pi/3}$ (équilatéral), imaginaire pur (rectangle), réel (alignés), module $1$ (isocèle).',
                    'Conclure en traduisant module et argument.'],
        'exemple_enonce': r'$a = 1 + i$, $b = 3 - i$, $c = 1 - i$. Nature de $ABC$ ?',
        'exemple_solution': r'$\dfrac{a - c}{b - c} = \dfrac{2i}{2} = i$.</p><p>Donc $CA = CB$ et $(\overrightarrow{CB}, \overrightarrow{CA}) \equiv \dfrac{\pi}{2}$ : $ABC$ est rectangle isocèle en $C$.',
        'piege': r'Mettre le sommet de l’angle au mauvais endroit : le point commun aux deux différences est le sommet.',
        'sur_le_site': [q(927, 'complexes-2sm-sanaa-serie2-ex9-b6'), q(921, 'complexes-2sm-sanaa-serie2-ex3-b5'), q(918, 'complexes-2sm-bac-ex4-b6')],
    },
    {
        'slug': '2sm-complexe-rotation', 'chapitre': CX,
        'type_question': 'Écriture complexe d’une rotation', 'technique': r'z′ − ω = e^{iθ}(z − ω)',
        'titre': r'Écrire la rotation de centre $\Omega$ et d’angle $\theta$, ou la reconnaître',
        'resume': r'$z’ - \omega = e^{i\theta}(z - \omega)$ ; inversement, $z’ = az + b$ avec $|a| = 1$ est une rotation d’angle $\arg a$.',
        'signaux': [r'« Donner l’écriture complexe de la rotation… », « vérifier que l’écriture complexe de $R$ est… ».'],
        'pourquoi': r'Tourner $M$ autour de $\Omega$, c’est multiplier le vecteur $\overrightarrow{\Omega M}$ par $e^{i\theta}$. '
                    r'Le centre est le seul point fixe : $\omega = a\omega + b$.',
        'methode': [r'Écrire $z’ = \omega + e^{i\theta}(z - \omega)$ et développer.',
                    r'Reconnaître : $z’ = az + b$, $|a| = 1$, $a \neq 1$ ; angle $\arg a$ ; centre $\omega = \dfrac{b}{1 - a}$.'],
        'exemple_enonce': r'Écriture complexe de la rotation de centre $\Omega(1)$ et d’angle $\dfrac{\pi}{2}$.',
        'exemple_solution': r'$z’ - 1 = i(z - 1)$.</p><p>Donc $z’ = iz + 1 - i$.',
        'piege': r'Écrire $z’ = e^{i\theta}z + \omega$ : la rotation tourne autour de $0$, pas de $\Omega$.',
        'sur_le_site': [q(927, 'complexes-2sm-sanaa-serie2-ex9-b8-1'), q(927, 'complexes-2sm-sanaa-serie2-ex9-b8-3')],
    },
    {
        'slug': '2sm-complexe-ensemble-points', 'chapitre': CX,
        'type_question': 'Ensemble de points M(z)', 'technique': 'Traduire en distances ou en angles',
        'titre': r'Trouver l’ensemble des $M(z)$ tels que $|z - a| = |z - b|$ ou que $\dfrac{z - a}{z - b}$ soit réel',
        'resume': r'$|z - a| = MA$ : égalité de distances = médiatrice, distance fixe = cercle ; argument fixé = droite ou demi-droite.',
        'signaux': [r'« Déterminer l’ensemble des points $M(z)$ tels que… » avec un module ou « … est réel / imaginaire pur ».'],
        'pourquoi': r'Le module d’une différence est une distance et l’argument d’un quotient est un angle : l’ensemble se lit '
                    r'en géométrie, sans calcul en $x$ et $y$.',
        'methode': [r'Écrire chaque module comme une distance : $|z - a| = AM$.',
                    r'$AM = BM$ : médiatrice de $[AB]$ ; $AM = r$ : cercle de centre $A$, de rayon $r$.',
                    r'$\dfrac{z - a}{z - b}$ réel : $M$ sur la droite $(AB)$ privée de $B$ ; imaginaire pur : cercle de diamètre $[AB]$ privé de $B$.',
                    r'Si ce n’est pas reconnaissable : poser $z = x + iy$ et calculer.'],
        'exemple_enonce': r'Ensemble des $M(z)$ tels que $|z - 2i| = |z + 1|$.',
        'exemple_solution': r'Avec $A(2i)$ et $B(-1)$ : $AM = BM$.</p><p>Donc l’ensemble est la médiatrice du segment $[AB]$.',
        'piege': r'Oublier d’exclure le point où le quotient n’est pas défini ($z = b$).',
        'sur_le_site': [q(931, 'complexes-2sm-sanaa-serie3-ex3-b3-2'), q(896, 'complexes-2sm-sanaa-ex8-b1'), q(931, 'complexes-2sm-sanaa-serie3-ex3-b4')],
    },
    {
        'slug': '2sm-complexe-forme-trigo-angle-moitie', 'chapitre': CX,
        'type_question': 'Forme trigonométrique', 'technique': 'Factoriser par l’angle moitié',
        'titre': r'Écrire $1 + e^{i\theta}$ ou $1 - z$ sous forme trigonométrique',
        'resume': r'$1 + e^{i\theta} = e^{i\theta/2}\left(e^{-i\theta/2} + e^{i\theta/2}\right) = 2\cos\dfrac{\theta}{2}\,e^{i\theta/2}$.',
        'signaux': [r'Une somme ou une différence de $1$ et de $e^{i\theta}$ (ou de deux exponentielles).'],
        'pourquoi': r'En sortant $e^{i\theta/2}$, la parenthèse devient $2\cos\dfrac{\theta}{2}$ (ou $2i\sin\dfrac{\theta}{2}$) par les formules '
                    r'd’Euler : un nombre réel fois une exponentielle, presque une forme trigonométrique.',
        'methode': [r'Factoriser par $e^{i\frac{\alpha + \beta}{2}}$ dans $e^{i\alpha} + e^{i\beta}$.',
                    r'Utiliser $e^{iu} + e^{-iu} = 2\cos u$ et $e^{iu} - e^{-iu} = 2i\sin u$.',
                    r'Vérifier le signe du facteur réel : s’il est négatif, ajouter $\pi$ à l’argument.'],
        'exemple_enonce': r'Pour $\theta \in ]0, \pi[$, écrire $1 + e^{i\theta}$ sous forme trigonométrique.',
        'exemple_solution': r'$1 + e^{i\theta} = 2\cos\dfrac{\theta}{2}\,e^{i\theta/2}$, avec $\cos\dfrac{\theta}{2} > 0$.</p><p>'
                            r'Donc le module est $2\cos\dfrac{\theta}{2}$ et un argument est $\dfrac{\theta}{2}$.',
        'piege': r'Garder un « module » négatif : $-2e^{i\alpha}$ a pour module $2$ et pour argument $\alpha + \pi$.',
        'sur_le_site': [q(930, 'complexes-2sm-sanaa-serie3-ex2-b4'), q(921, 'complexes-2sm-sanaa-serie2-ex3-b4')],
    },
]
