# Color Clues

**Apunta el mòbil a qualsevol cosa i veuràs els colors que confons.** Color Clues és una app de càmera per a persones daltòniques. Tries un color i la resta es torna grisa, mentre que aquell color queda marcat amb ratlles brillants que es mouen i que es veuen tinguis la visió que tinguis.

**[Obre l'app](https://emanjarin.github.io/color-clues/)** · **[Baixa-la per a Android](https://github.com/emanjarin/color-clues/releases/latest)** · [English version](README.md)

![Inici, test, resultat, vermell ressaltat i nom del color](docs/screens.png)

*Pantalles d'exemple d'una prova simulada, amb un dibuix en lloc de la càmera.*

- **Ressaltar un color.** Fins a quatre botons, triats entre dotze colors. Per defecte, Vermell i Verd.
- **Dir un color.** Apuntes amb el cercle i en llegeixes el nom: «Verd fosc», o «Blau fosc o lila» quan va just.
- **Descobrir què confons.** Un test de 2 o 3 minuts ensenya què no veus, proposa botons i n'estima el tipus: deutan, protan o tritan.
- **Ajustar la llum.** Toques una cosa blanca i es treu el to groc o blau d'una bombeta o d'una ombra.
- **Català, castellà, anglès i francès**, segons l'idioma del mòbil.
- **Privada.** Sense compte, anuncis ni seguiment. Les imatges no surten mai del mòbil.

> **No és un producte mèdic.** El test només s'ha comprovat amb visió simulada, encara no amb un grup de persones reals. No pot diagnosticar res. Un oftalmòleg, sí.

## Contingut

1. [Instal·lar-la](#installar-la)
2. [Fer-la servir](#fer-la-servir)
3. [Com reconeix els colors](#com-reconeix-els-colors)
4. [Com funciona el test](#com-funciona-el-test)
5. [Què s'ha comprovat i què no](#què-sha-comprovat-i-què-no)
6. [Ajuda a comprovar el test](#ajuda-a-comprovar-el-test)
7. [Privacitat](#privacitat)
8. [Desenvolupament](#desenvolupament)
9. [Publicar-ne una còpia](#publicar-ne-una-còpia)
10. [Referències](#referències)
11. [Crèdits i llicència](#crèdits-i-llicència)

<a id="installar-la"></a>
## Instal·lar-la

### iPhone i iPad

A iOS, Color Clues és una web que s'instal·la. No és a l'App Store.

1. Obre <https://emanjarin.github.io/color-clues/> amb **Safari**.
2. Toca **Compartir** i després **Afegir a la pantalla d'inici**.
3. Obre-la des de la icona nova i permet la càmera.

Després de la primera visita també funciona sense connexió. Cal un iOS recent; per les funcions web que fa servir, el mínim raonable és el 15.5.

### Android

Obre <https://emanjarin.github.io/color-clues/> amb Chrome i tria **Instal·la l'aplicació**, o baixa l'APK de l'[última versió](https://github.com/emanjarin/color-clues/releases/latest) i obre'l. Android demana permís per instal·lar apps de fora de Google Play. Cal Android 6 o posterior, amb el WebView al dia.

Quan demani la càmera, tria **Mentre es fa servir l'app**.

## Fer-la servir

| Vols | Fes això |
|---|---|
| Trobar un color | Toca el seu botó. Les ratlles el marquen i la resta queda grisa |
| Agafar-ne més tons, o menys | Mou el lliscador cap a **Ampli** o cap a **Estricte** |
| Saber de quin color és una cosa | Toca **Quin color és** i apunta amb el cercle |
| Mirar-ho amb calma | Toca la imatge per aturar-la i torna-la a tocar per continuar |
| Corregir una llum groga o blava | Toca **Ajusta la llum** i després una cosa blanca |
| Canviar els botons o fer el test | Toca **Personalitza** |

Si el color triat no surt enlloc, l'app ho diu («No es veu vermell»).

El punt mig del lliscador és estricte expressament: Vermell deixa fora el rosa, el marró i el taronja. Verd vol dir *tots* els verds, del llima a l'oliva i al verd fosc.

## Com reconeix els colors

El primer prototip feia servir límits fixos de to i saturació. Trobava els verds purs i es perdia la majoria dels reals: oliva, militar, sàlvia, llima i fullatge. Apujar la sensibilitat només hi afegia colors equivocats.

La versió actual es fa una altra pregunta: **com anomenaria aquest color la majoria de la gent?**

1. **Aprendre els noms.** L'enquesta de colors de Randall Munroe va demanar a voluntaris que posessin nom als colors de la seva pantalla [1]. De 3,4 milions de respostes, `tools/survey.py` es queda els 1,74 milions que pot assignar a 15 grups: els dotze botons més blanc, negre i beix. El model només aprèn de qui va dir que no era daltònic.
2. **Una taula de probabilitats.** Per a cadascun dels 32 × 32 × 32 colors, `assets/colors.bin` guarda com de probable és cada nom. La mateixa idea, aprendre els noms de molts exemples reals en lloc de fixar fronteres a mà, es descriu a [2].
3. **Una puntuació per botó.** La puntuació d'un píxel és la probabilitat del color triat dividida per la suma d'aquesta i la del rival més fort. Alguns rivals pesen més o menys, segons les fotos de prova: per exemple, molta gent diu «verd» a turqueses foscos. Els píxels gairebé grisos queden fora, segons el croma d'OKLab [3].
4. **Objectes sencers.** El xip gràfic puntua la imatge a mitja mida, i després cada punt segueix la majoria del seu voltant. Així s'omplen forats i es treuen vores falses.

**Quin color és** fa la mitjana dels píxels del cercle, agafa el nom més probable i hi afegeix «fosc» o «clar» segons la claredat OKLab. Si el segon nom té més del 60 % de la probabilitat del primer, mostra tots dos.

**La correcció automàtica de la llum** es va provar i descartar, perquè empitjorava els resultats amb les fotos de prova. Tocar un blanc va ajudar amb una de les dues càmeres provades: per això és un botó i no l'opció per defecte.

## Com funciona el test

Cada pantalla té nou rajoles, i una és d'un altre color. La toques, o toques «No ho veig». La brillantor de les rajoles varia a l'atzar perquè no doni pistes. Aquest tipus de soroll de brillantor el van introduir investigadors de Cambridge per als tests de visió del color amb ordinador [4].

El test barreja dos grups de preguntes, unes 30 en total.

### 1. Quins colors confons?

Cinc parelles quotidianes: rosa/gris, lila/blau, verd/marró, llima/groc i vermell/verd. Cadascuna comença amb una diferència mitjana. Si la veus, es repeteix per assegurar-ho. Si la falles, es mostra la diferència sencera fins que dues respostes coincideixen. Un sol toc, per sort o per descuit, no decideix mai res.

Les parelles que falles es converteixen en els botons proposats, i el resultat t'ensenya aquelles rajoles amb ratlles sobre la diferent.

### 2. De quin tipus és?

La visió del color fa servir tres menes de cons. Quan una funciona diferent, alguns colors costen de distingir:

| Tipus | Cons afectats | Confusions típiques |
|---|---|---|
| **Deutan** | Sensibles al verd (M) | Verds, marrons i vermells; rosa i gris |
| **Protan** | Sensibles al vermell (L) | La mateixa família, i els vermells es veuen més foscos |
| **Tritan** | Sensibles al blau (S) | Blau i verd; groc i rosa. Poques vegades és hereditari |

La deficiència vermell-verd afecta un 8 % dels homes i un 0,4 % de les dones d'origen europeu, i entre un 4 i un 6,5 % dels homes d'origen xinès i japonès [5].

Cada tipus té una *línia de confusió*: una direcció de l'espai de color al llarg de la qual els colors semblen iguals a qui no té aquell con. El test surt del gris i avança per cada línia. Si una necessita un color molt més fort que les altres, apunta a aquell tipus. És el principi del Cambridge Colour Test [4], i l'app fa servir els punts de confusió publicats en aquell article:

| Línia | CIE 1931 x, y | CIE 1976 u′, v′ |
|---|---|---|
| Protan | 0,747, 0,253 | 0,658, 0,501 |
| Deutan | 1,40, −0,40 | −1,217, 0,783 |
| Tritan | 0,171, 0 | 0,257, 0 |

Després de cada resposta, l'app actualitza l'estimació del color més feble que pots veure i fa la pregunta següent a prop d'aquell punt. Aquest mètode bayesià segueix QUEST [6].

**Llegir el resultat.** «Fort» vol dir que el pas visible supera 0,1 en u′v′, «moderat» que supera 0,055 i «lleu» que queda per sota. Els resultats vermell-verd comencen a 0,03 i el tritan a 0,045. Aquestes fronteres són aproximacions de l'autor. Al test de Cambridge, els adults joves amb visió normal no passen de 0,01, 0,01 i 0,015 a les tres línies [7], però aquell test fa servir una pantalla calibrada i figures diferents, i els seus valors no es poden copiar a un mòbil.

Si protan i deutan surten massa igualats, l'app diu «vermell-verd» i no endevina.

### 3. Són respostes de debò?

- **Preguntes fàcils.** Unes quantes mostren blau fosc contra groc clar, que s'hauria de veure amb qualsevol tipus. Fallar-ne dues o més anul·la el resultat.
- **Massa ràpid.** Un toc abans de mig segon no compta, i l'app ho diu.
- **El mateix lloc.** Tocar gairebé sempre la mateixa rajola en fallar anul·la el resultat.
- **Encallat.** Al cap de 15 segons, l'app recorda que «No ho veig» també és una resposta útil.

Quan s'anul·la un resultat, l'app explica per què i ofereix repetir-lo.

## Què s'ha comprovat i què no

### Trobar colors

24 llapis de colors, amb els noms que els va posar una persona voluntària amb visió normal. Lliscador al mig. «Errors» compta les mostres d'altres colors marcades per equivocació. No hi compten els llapis que, pel nom que van rebre, són ambigus per a aquell botó.

| Botó | Sis fotos, trobats | Sis fotos, errors | Una imatge de vídeo, trobats | Errors |
|---|---|---|---|---|
| Vermell | 10 de 12 | 0 de 132 | 2 de 2 | 0 de 22 |
| Verd | 17 de 18 | 0 de 120 | 3 de 3 | 0 de 20 |
| Lila | 10 de 12 | 0 de 132 | 2 de 2 | 0 de 22 |
| Marró | 10 de 12 | 0 de 126 | 2 de 2 | 0 de 21 |
| Rosa | 12 de 12 | 7 de 132 | 2 de 2 | 0 de 22 |
| Blau | 19 de 24 | 6 de 120 | 3 de 4 | 1 de 20 |

Amb la mateixa imatge de vídeo, el prototip marcava com a vermells un llapis rosa i dos de marrons.

Cal tenir en compte:

- Les fotos també van servir per ajustar l'app. Vermell, Verd i Rosa no es van ajustar amb la imatge de vídeo; Lila, Blau i Marró, sí.
- Un sol joc de llapis, una sola persona voluntària i gairebé sempre un mateix mòbil és una mostra petita.
- Punts febles: l'oliva molt apagat, el granat a l'ombra i els botons Gris, Taronja i Llima. La llum artificial no s'ha mesurat.

### El test

A cada fila, 100 persones simulades van fer el test sencer a l'app real. La visió es va simular amb les matrius de Machado, Oliveira i Fernandes [8], amb una mica de soroll i algun toc distret. Les matrius de les formes lleus són aproximades.

| Persona simulada | Resultat |
|---|---|
| Visió normal | 98 cap senyal clar, 2 anul·lats |
| Deutan fort | 99 deutan, 1 anul·lat |
| Protan fort | 99 protan, 1 «vermell-verd» |
| Deutan mitjà | 38 deutan, 58 «vermell-verd», 3 cap senyal clar, **1 protan** |
| Protan mitjà | 34 protan, 58 «vermell-verd», 1 cap senyal clar, **7 deutan** |
| Deutan o protan lleu (200) | 191 **cap senyal clar** |
| Tritan | 92 tritan, 8 cap senyal clar |
| Tocs a l'atzar, sempre la mateixa rajola o només «No ho veig» (300) | 300 anul·lats |

És a dir: les formes fortes es distingeixen, les mitjanes sovint es queden en «vermell-verd» i **les lleus gairebé sempre s'escapen**.

Una simulació comprova que la lògica és coherent. No demostra que el test funcioni amb persones. Les pantalles no estan calibrades, i la brillantor, els modes nocturns, els filtres de pantalla i les ulleres tintades canvien els colors.

### Dispositius

| | Comprovat |
|---|---|
| Android, un sol mòbil | Càmera, orientació, unes 60 imatges per segon, sortir i tornar a entrar. Fet amb versions anteriors |
| iPhone | **Encara no en cap de real.** Les pantalles, els idiomes i el ressaltat s'han provat amb WebKit, el motor de Safari, amb un dibuix en lloc de la càmera |

## Ajuda a comprovar el test

El més útil és el resultat d'algú que ja sap com és la seva visió del color.

1. Apuja la brillantor. Desactiva la llum nocturna, Night Shift, True Tone i qualsevol filtre de color.
2. Posa't lluny del sol directe i treu-te les ulleres tintades.
3. Fes el test **dues vegades** i apunta els dos resultats.
4. Obre una incidència (*issue*) amb el model de mòbil, els dos resultats i com se sap quina visió té: mai provada, test de làmines o examen clínic.

No hi posis noms ni res que identifiqui ningú. Els resultats de gent amb visió **normal** són igual d'importants: si els surt algun tipus, els límits són massa estrictes.

Abans que ningú se'n refiï, caldria comparar el test amb una referència clínica, com un anomaloscopi, en un nombre raonable de persones. A [9] hi ha una visió clínica general de les deficiències de visió del color i de com s'examinen.

## Privacitat

- La imatge de la càmera es processa al mòbil. No es desa ni s'envia mai.
- Els botons i la posició del lliscador es guarden al mòbil. Les respostes del test no es guarden.
- L'app d'Android no té permís d'internet.
- La versió web es baixa del lloc que l'allotja, que pot veure la visita, com amb qualsevol web.

## Desenvolupament

L'app web no té frameworks ni cal compilar-la: és la carpeta `assets/`.

```
assets/             tota l'app, i també la web
  index.html  app.css  app.js
  i18n.js           tots els textos, en quatre idiomes
  colors.bin        probabilitats de cada nom de color
src/                embolcall d'Android (un fitxer Java amb un WebView)
build.sh            fa l'APK sense Gradle
tools/              model de color, mesures i geometria del test
test/               proves amb navegador i persones simulades
```

**Executar-la a l'ordinador**

```sh
python3 -m http.server 8000 -d assets      # i obre http://localhost:8000
```

Els navegadors només permeten la càmera a `localhost` o amb HTTPS.

**Compilar l'app d'Android** (Ubuntu)

```sh
sudo apt install adb aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 openjdk-21-jdk-headless
echo 'tria-una-contrasenya' > key.pass      # només el primer cop
./build.sh                                  # build/ColorClues.apk
./build.sh install                          # versió de depuració, al mòbil connectat per USB
```

El primer cop es crea la clau de signatura `key.jks`. Guarda-la bé amb `key.pass`, fora del repositori: Android només accepta actualitzacions signades amb la mateixa clau.

**Proves**

```sh
python3 -m venv .venv && .venv/bin/pip install playwright numpy pillow scipy && .venv/bin/playwright install webkit
.venv/bin/python test/people.py 40          # persones simulades fan el test (cal Chrome)
.venv/bin/python test/langs.py webkit       # tots els idiomes a totes les pantalles, motor de l'iPhone
.venv/bin/python test/langs.py chromium
.venv/bin/python test/names.py              # nom que rep cada llapis
python3 tools/axes.py                       # línies de confusió en una pantalla normal
```

Les fotos que fan servir `tools/bench.py`, `tools/video.py` i `test/light.py` no són al repositori.

**Refer el model de color**

```sh
mkdir -p data/raw && curl -o data/raw/colorsurvey.tar.gz https://xkcd.com/color/colorsurvey.tar.gz
tar xzf data/raw/colorsurvey.tar.gz -C data/raw mainsurvey_sqldump.txt
python3 tools/survey.py && python3 tools/export.py
```

**Afegir un idioma.** Copia un bloc d'`assets/i18n.js`, tradueix-lo i posa-hi el codi de dues lletres. `test/langs.py` avisa si falten textos o si alguna etiqueta no hi cap.

<a id="publicar-ne-una-còpia"></a>
## Publicar-ne una còpia

1. Crea un repositori buit a GitHub i puja-hi aquest a la branca `main`.
2. A **Settings > Pages**, tria **GitHub Actions** a **Source**.
3. A la pestanya **Actions**, executa **Publish web app** si encara no s'ha executat. A partir d'aquí, cada canvi a `assets/` es publica sol.
4. L'adreça és `https://EL-TEU-USUARI.github.io/EL-TEU-REPOSITORI/`. És l'enllaç per a l'iPhone.
5. Per a Android, crea una **Release** i adjunta-hi l'APK.

Les webs de GitHub Pages són públiques. Amb un compte gratuït, el repositori també ho ha de ser.

## Referències

La llista completa, amb els enllaços DOI, és al [README en anglès](README.md#references). Els números coincideixen:

1. Munroe (2010), enquesta de colors d'xkcd.
2. van de Weijer, Schmid, Verbeek i Larlus (2009), noms de color apresos d'imatges reals.
3. Ottosson (2020), espai de color OKLab.
4. Regan, Reffin i Mollon (1994), el Cambridge Colour Test i els punts de confusió.
5. Birch (2012), prevalença mundial de la deficiència vermell-verd.
6. Watson i Pelli (1983), QUEST.
7. Paramei i Oakley (2014), valors normals per edats.
8. Machado, Oliveira i Fernandes (2009), simulació de la visió daltònica.
9. Simunovic (2010), revisió clínica.

Color Clues pren idees d'aquests treballs. Els seus autors no l'han revisat ni avalat, i no és el Cambridge Colour Test.

## Crèdits i llicència

Els noms dels colors surten de l'enquesta d'xkcd, de Randall Munroe i els seus voluntaris.

Color Clues es publica amb la [llicència MIT](LICENSE): la pots fer servir, modificar i compartir, mentre hi mantinguis l'avís de copyright.
