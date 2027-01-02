<script>
  import { app, load } from '../lib/store.svelte.js'
  import { M } from '../lib/metrics.js'
  import { day, int, pc } from '../lib/fmt.js'
  let d = $state(null); load('debats').then((x) => (d = x))
</script>
<div class="head"><h1>Méthode et limites</h1><p class="lead">D'où viennent les chiffres, comment ils sont calculés, et ce qu'ils ne disent pas.</p></div>
<div class="panel art">
  <h2>D'où viennent les données</h2>
  <p>Open data de l'Assemblée nationale (acteurs, scrutins, amendements, dossiers, agenda, questions, comptes rendus), HATVP (déclarations d'intérêts) et Sénat, sous Licence Ouverte. La partie Sénat a <a href="#/senat/comprendre">sa propre méthode</a>. Le site est recalculé chaque nuit. Mise à jour : {day(app.meta.maj)}, dernier scrutin : {day(app.meta.dernier)}.</p>
  <h2>Ce que la participation ne dit pas</h2>
  <ul><li>La participation moyenne est basse ({pc(app.meta.part)}) parce que l'essentiel des scrutins porte sur des amendements, votés par les seuls députés spécialistes ou de permanence. Les votes importants, à {pc(app.meta.partsol)}, sont plus parlants.</li><li>Les congés maladie, maternité et les missions ne sont pas publiés. Un chiffre bas peut avoir une raison que nous ignorons.</li><li>Les présidents (Assemblée, groupes, commissions) et les anciens ministres sont exclus par défaut des classements, car leur fonction les tient loin du vote.</li><li>Un suppléant n'est compté qu'à partir de sa prise de fonction réelle, pas de la date d'élection du titulaire.</li><li>Les votes à main levée, majoritaires, ne laissent aucune trace nominative.</li><li>Pour une motion de censure, seuls les votes pour sont recensés : ne pas la voter n'est pas compté comme une absence.</li></ul>
  <h2>Contradictions</h2>
  <p>« Voter contre sa signature » compare la liste des signataires d'un amendement et le vote nominatif sur ce même amendement, rapprochés par numéro, date et nom d'auteur. Un amendement peut avoir été modifié avant le vote : c'est un indice, pas une preuve d'hypocrisie. Le lien vers le scrutin et l'amendement permet de vérifier.</p>
  <h2>Défaites évitables</h2>
  <p>On suppose que tous les absents d'un groupe auraient voté comme sa majorité, et que personne d'autre n'aurait changé son vote. C'est un calcul, pas une contre-histoire : si un groupe se mobilise, les autres aussi.</p>
  <h2>Liens et copinages</h2>
  <p>Cosigner un texte ou voter de la même façon ne prouve ni amitié ni entente. L'indice « fois plus que la norme » compare deux députés à la moyenne des paires de leurs deux groupes.</p>
  <h2>Meilleurs, pires, comportements et neutres</h2>
  <p>Le palmarès ne parle de meilleurs et de pires que lorsque les deux bouts ont un sens : venir voter, siéger en commission. Pour un comportement négatif (vocabulaire hostile, vote contre sa propre signature) ou positif (courtoisie, amendements adoptés), il ne montre que les plus concernés : être à zéro est banal, pas exemplaire. Ce choix est le nôtre et reste discutable. L'âge, la loyauté ou le temps de parole sont neutres : le classement montre les extrêmes sans les juger. Pour les groupes, on utilise le calcul le plus juste selon l'indicateur (tous les votes du groupe, médiane ou moyenne par député), indiqué sous chaque carte. Les non-inscrits, qui ne forment pas un groupe, n'y sont pas classés.</p>
  <h2>Corrélations de l'onglet Bizarreries</h2>
  <p>Corrélation de rang (Spearman) entre deux chiffres, chez les députés ayant siégé pour au moins 1 000 scrutins, hors non-inscrits. On la recalcule ensuite « à groupe égal », en comparant chacun aux membres de son propre groupe : si le lien disparaît, il venait de l'étiquette politique. Un lien qui résiste reste une coïncidence statistique, pas une cause.</p>
  <h2>Cartes</h2>
  <p>Une zone vaut la moyenne de ses députés classables ; avec un ou deux députés, elle décrit des personnes, pas un territoire. Les couleurs partagent les zones en cinq parts à peu près égales : deux teintes voisines peuvent cacher un écart minime. « Écart au groupe » retire la médiane du groupe politique de chacun, car les groupes ne sont pas élus aux mêmes endroits. La distance à Paris est calculée à vol d'oiseau depuis le centre de la circonscription, sans tenir compte du temps de trajet. Contours simplifiés du ministère de l'Intérieur.</p>
  <h2>Tonalité</h2>
  <p>Trois listes de mots, publiées ci-dessous, comptées pour 1 000 mots prononcés. Pas d'intelligence artificielle, pas de détection d'ironie ni de négation : « ce n'est pas une honte » compte comme hostile.</p>
  {#if d}{#each Object.entries(d.lex) as [k, l]}<p class="lex"><b>{k[0].toUpperCase() + k.slice(1)}</b> : {l.join(', ')}.</p>{/each}{/if}
  <h2>Projections</h2>
  <p>Fréquences passées des positions de chaque groupe selon l'auteur du texte, la nature du vote et le thème. Aucune information sur l'actualité, les négociations ou le contenu du texte. La fiabilité est mesurée sur des mois que le modèle n'a pas vus.</p>
  <h2>Thèmes</h2>
  <p>Attribués automatiquement d'après les mots du titre. Un texte n'a qu'un thème, et il arrive que ce ne soit pas le meilleur.</p>
  <h2>Argent public</h2>
  <p>La rubrique <a href="#/budget">Budget</a> utilise les comptes nationaux d'Eurostat et de l'Insee, qui additionnent État, Sécurité sociale et collectivités selon des règles communes à toute l'Europe. Ces règles diffèrent de celles du budget voté : les deux totaux ne se comparent pas directement.</p>
  <ul><li>Les impôts ne sont en général pas réservés à une dépense. « À quoi sert cet impôt » est donc un calcul au prorata : chaque caisse est supposée dépenser toutes ses recettes de la même façon, versements aux autres caisses compris. Il ne tient pas compte des rares recettes affectées.</li><li>La CSG et la CRDS sont attribuées en entier à la Sécurité sociale. Les versements croisés entre deux caisses sont ramenés à leur solde.</li><li>Recettes et dépenses viennent de publications de dates différentes : les deux côtés peuvent s'écarter de moins de 1 %.</li><li>Les lignes d'impôts de l'Insee ne recoupent pas toujours les catégories européennes. L'écart est affiché, parfois en négatif, sous « Autres et écarts de classement ».</li><li>Ces comptes sont annuels. Ils sont mis à jour à la main, pas chaque nuit.</li></ul>
  <h2>Toutes les définitions</h2>
  <table><tbody>{#each Object.values(M) as m}<tr><td><b>{m.s}</b></td><td>{m.d}<br /><span class="mut">{m.w}</span></td></tr>{/each}</tbody></table>
</div>
<style>.art { display: grid; gap: 12px; padding: 30px; } .art h2 { margin-top: 16px; } .art h2:first-child { margin: 0; } ul { margin: 0; padding-left: 20px; max-width: 74ch; display: grid; gap: 5px; } .lex { font-size: .85rem; color: var(--ink2); max-width: 90ch; } td { vertical-align: top; }</style>
