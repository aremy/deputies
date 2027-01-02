<script>
  import { int, day } from '../../lib/fmt.js'
  import { S } from '../senat.svelte.js'
  import { I, FAMS, PART } from '../indic.js'
  const m = S.meta
</script>
<div class="head"><h1>Comprendre le Sénat</h1><p class="lead">L'autre assemblée du Parlement vote les mêmes lois, mais ne fonctionne pas comme l'Assemblée. Comparer leurs chiffres ligne à ligne serait trompeur.</p></div>
<div class="grid g2">
  <div class="panel"><h2>Élus par des élus</h2><p>348 sénateurs sont choisis pour six ans par environ 160 000 grands électeurs, surtout des conseillers municipaux. La moitié des sièges est renouvelée tous les trois ans, et le Sénat ne peut pas être dissous. Sa majorité est donc plus stable que celle de l'Assemblée.</p></div>
  <div class="panel"><h2>Un texte, deux lectures</h2><p>Un texte doit être voté dans les mêmes termes par les deux assemblées. Sinon, sept députés et sept sénateurs cherchent un compromis en commission mixte paritaire. S'ils échouent, le Gouvernement peut laisser l'Assemblée trancher seule. Pour modifier la Constitution, l'accord du Sénat est obligatoire.</p></div>
  <div class="panel"><h2>Le vote ne prouve pas la présence</h2><p>Lors d'un scrutin public ordinaire, un seul sénateur peut déposer les bulletins de tout son groupe. Presque chacun affiche donc plus de 95 % de participation. Ce site n'en tire aucun classement : il s'appuie sur les présences relevées en commission et en séance.</p></div>
  <div class="panel"><h2>La mise au point</h2><p>Un sénateur dont le bulletin ne correspond pas à son choix peut le faire noter au compte rendu. Le résultat ne change pas. {int(m.fix)} mises au point ont été relevées depuis octobre 2023.</p></div>
</div>
<section class="sect"><h2>Chaque indicateur</h2><p>Toutes les définitions, avec leur utilité.</p>
  <div class="panel"><dl>{#each FAMS as f}<div class="fam">{f}</div>{#each Object.values(I).filter((x) => x.fam === f) as x}<dt>{x.s}</dt><dd>{x.d} <span class="mut">{x.w}</span></dd>{/each}{/each}<dt>{PART.s}</dt><dd>{PART.d} <span class="mut">{PART.w}</span></dd></dl></div></section>
<section class="sect"><h2>Sources, méthode et limites</h2>
  <div class="panel met">
    <p><b>Sources.</b> Les cinq bases publiées par le Sénat sur <a href="https://data.senat.fr/" target="_blank" rel="noopener">data.senat.fr</a> : sénateurs et activités, dossiers législatifs et scrutins, amendements, questions, comptes rendus. Licence Ouverte. Déclarations d'intérêts : HATVP.</p>
    <p><b>Période.</b> Depuis le {day(m.debut)}, ouverture de la session qui suit les élections sénatoriales de septembre 2023. Mise à jour le {day(m.maj)}.</p>
    <p><b>Vérification.</b> Les votes nominatifs sont recomptés et comparés aux totaux officiels : {int(m.conformes[0])} scrutins sur {int(m.conformes[1])} sont identiques, les autres diffèrent de quelques voix dans la base elle-même. Au-delà de 2 % d'écarts, la mise à jour s'arrête.</p>
    <p><b>Classements.</b> Seuls les sénateurs en exercice ayant siégé au moins {m.moismin} mois depuis octobre 2023 sont classés. La moitié du Sénat a été renouvelée en octobre 2026, et les nouveaux élus n'ont pas encore assez de recul. Les présidents (Sénat, commissions, groupes), vice-présidents et anciens ministres sont à part, car leur activité est différente.</p>
    <p><b>Présence.</b> Ce sont les relevés du Sénat. Une réunion sans relevé est ignorée. Les absences pour maladie, maternité ou mission ne sont pas distinguées, et les élus d'outre-mer partent avec un fort désavantage.</p>
    <p><b>Amendements.</b> Seule la dernière version de chacun compte. Ceux d'un rapporteur sont souvent ceux de la commission, ce qui gonfle son taux d'adoption et celui de son groupe.</p>
    <p><b>Groupes.</b> Un vote est comparé à la position du groupe auquel le sénateur appartenait ce jour-là. Un groupe qui a changé de nom garde son historique.</p>
    <p><b>Ce qui manque.</b> Le Sénat ne publie ni la durée des interventions, ni les réactions de la salle, ni les délégations de vote sous une forme exploitable. Ce site n'a donc pas repris, pour le Sénat, le temps de parole, le vocabulaire, les bizarreries ni les projections.</p>
  </div></section>
<style>.panel h2 { margin-bottom: 8px; font-size: 1.25rem; } dl { margin: 0; display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 8px 20px; font-size: .92rem; } dt { font-weight: 600; } dd { margin: 0; } .fam { grid-column: 1 / -1; font: 640 1.05rem var(--disp); margin-top: 10px; } .met { display: grid; gap: 12px; } .met p { max-width: 82ch; } @media (max-width: 620px) { dl { grid-template-columns: minmax(0, 1fr); gap: 2px; } dd { margin-bottom: 8px; } }</style>
