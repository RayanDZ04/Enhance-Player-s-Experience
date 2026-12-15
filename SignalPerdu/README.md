# Sprint 3 : Niveau 1, « SIGNAL PERDU »

Projet Unreal Engine 5.9, 100 % Blueprint (aucun C++). Le niveau a été construit dans l'éditeur via **Unreal MCP** (serveur intégré à UE 5.9 : Blueprint DSL, Python éditeur, Sequencer, UMG, SceneCapture). Les assets sont des assets éditeur classiques, modifiables dans l'interface.

Ouvrir : `Sprint3/Sprint3.uproject` (UE 5.9). Carte : `/Game/Signal/Maps/L_SignalPerdu`.

## Direction artistique : réaliste low poly rétro, feedback moderne

- Géométrie low poly à facettes, matériaux unis sans textures fines, brouillard épais coloré.
- Post-process « rétro sans être vieux » (`M_PP_Retro`) : légère pixellisation, postérisation des couleurs, décalage chromatique, vignette. Lumière moderne (Lumen) pour le charme.
- Feedback « moderne » poussé à fond : camera shakes, flash d'écran, aberration chromatique pulsée, lumières dynamiques, sons spatialisés, HUD réactif.

## Pré-requis communs au sprint

| Pré-requis | Dans ce niveau |
|---|---|
| Feedback caméra | Shakes `CS_Tick` / `CS_Good` / `CS_Error` / `CS_Rumble` / `CS_Slam`, glissement de la cinématique jusqu'à la caméra du joueur |
| Feedback son | Battement de cœur « chaud/froid » sur l'énigme, buzz d'erreur, carillon par bonne réponse, stingers de balise |
| Feedback lumière | Fil de lumière à suivre, balises colorées pulsantes, lumières de la salle qui réagissent à chaque essai |
| Feedback HUD | HUD rétro propre au niveau (`WBP_SignalHUD`) : objectif, flash vert/rouge, viseur qui pulse quand on vise juste |
| Contourner la difficulté | Conduit d'aération caché qui évite l'arène ; l'énigme peut aussi se résoudre « à l'oreille » grâce au feedback chaud/froid |
| Puzzle de fin | La Salle des Signaux (voir ci-dessous) |
| Cinématique au spawn | `LS_Intro` : plans « diapositives » face au personnage, puis glissement jusqu'à sa caméra exacte, sans transition |

## Déroulé du niveau

1. **Cinématique `LS_Intro`** : trois plans fixes « diapositives » sur le personnage, vu de face, avec cuts secs et flash de projecteur. La caméra passe ensuite derrière lui et glisse jusqu'à la position et l'orientation exactes de sa caméra première personne. La main passe au joueur sans fondu.
2. **Le Quai** : on suit le **fil de lumière** au sol. Première balise : **BLEUE**.
3. **L'Arène** : combat (ennemis de la variante Arena Shooter), fusil à ramasser, feedback maximal.
   - *Chemin alternatif* : un conduit d'aération signalé par des néons qui grésillent (ouverture dans le mur sud du quai) permet d'éviter l'arène et ressort au début du couloir.
4. **Le Couloir** : deuxième balise **ROUGE** à l'entrée, troisième balise **JAUNE** au fond.
5. **La Salle des Signaux** (énigme de fin) : quatre émetteurs (bleu, rouge, jaune, vert) et une porte scellée. L'inscription dit : *« Rejoue le chemin de la lumière. »*
   - La solution est l'ordre dans lequel le joueur a croisé les balises : **Bleu → Rouge → Jaune**, puis **Vert**, la couleur de la porte elle-même.
   - On active un émetteur en tirant dessus. Bonne réponse : carillon, lumière qui monte, petit shake. Erreur : buzz, flash rouge, shake fort, tout se réinitialise.
   - *Feedback chaud/froid* : quand on vise le bon émetteur suivant, le viseur pulse et le battement de cœur accélère. Un joueur attentif peut donc résoudre l'énigme sans s'être souvenu des couleurs.
6. **Fin** : la porte s'ouvre et la cinématique `LS_Outro` traverse la porte. Écran « NIVEAU 1 TERMINÉ ».

## Contenu principal (`/Game/Signal`)

- `Maps/L_SignalPerdu`
- `Blueprints/` : `BP_SignalBeacon`, `BP_SignalEmitter`, `BP_SignalDoor` (logique de l'énigme, ordre éditable via la variable `Solution`), `BP_VentHint`, `BP_ObjectiveTrigger` (change l'objectif du HUD), `BP_LevelDirector` (messages de début), `BPFL_Signal` (`Punch` = shake + flash + son en un nœud, `Hud`)
- `Feedback/` : camera shakes `CS_*`, `MPC_Feedback`
- `Materials/` : `M_LowPoly`, `M_Glow`, `M_Trail` (fil de lumière), `M_PP_Retro` et leurs instances
- `Audio/` : sons synthétisés (sources `.wav` dans `SourceAudio/`)
- `UI/WBP_SignalHUD`
- `Cinematics/LS_Intro`, `Cinematics/LS_Outro`

## Assets personnalisés (kit low poly)

Tous les meshes sont générés avec **Blender 5.2** (`Tools/kit.py`, FBX dans `SourceMeshes/`) puis importés dans `/Game/Signal/Meshes` : habillage de murs modulaire 200 cm (variantes A/B en 3 hauteurs), pilastres, portiques, pilier hexagonal, poutres, lampes, conteneurs, barrières, caisses, barils, terminaux, générateur, casiers, étagères, câbles, grilles de sol, nervures et ventilateur du conduit, ainsi que les pièces des Blueprints (balise, émetteur, porte). Scripts de pipeline dans `Tools/ue/`.

## Tester

Ouvrir le projet dans UE 5.9 (la carte se charge au démarrage), puis Play. Solution de l'énigme : **Bleu → Rouge → Jaune → Vert**.


## Gameplay, règles et feedback (mise à jour)

**Règles** (affichées en bas à gauche du HUD) : clic = laser (recul + flash), double saut, rouge = ennemi qui te tire dessus avec les mêmes lasers, kills enchaînés = combo × score, suis le fil de lumière jusqu'à la sortie.

- Lasers cyan (joueur) / rouges (ennemis) avec petite explosion lumineuse à l'impact (`BP_LightBurst`).
- `BP_Juice` : combo, score, hit-stop au kill, flash coloré, recul caméra (`CS_Shot/Hit/Kill`), post-process psychédélique (teinte, onde de choc, zoom radial, glitch, aberration) qui monte avec le combo ; IA qui strafe et saute.
- Joueur rapide : vitesse 950, double saut, contrôle aérien 0,9, gravité 1,5.
- Personnages et armes : modèles low poly perso (`Tools/chars.py`) montés sur les squelettes du template par `BP_Dresser`.
- Outils : `Tools/mcp/signal_mcp.py` (pont stdio vers l'éditeur UE ouvert) et scripts Python dans `Tools/ue/`.
- Ouvrir avec **UE 5.9** ; après un clone, lancer `git lfs pull` (meshes FBX en LFS).

## Exécutable
Build Windows déjà packagé : `Bureau\Sprint3_Build\Windows\Sprint3.exe`. Pour le régénérer : `RunUAT BuildCookRun -project=Sprint3.uproject -platform=Win64 -clientconfig=Development -cook -allmaps -build -stage -pak -archive -archivedirectory=<dossier>`.
